"""Get Dublin postal districts from Wikipedia and save them as JSON and CSV."""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup, Tag


# This is the webpage given in the question.
SOURCE_URL = "https://en.wikipedia.org/wiki/List_of_Dublin_postal_districts"
OUTPUT_DIRECTORY = Path(__file__).resolve().parent
JSON_FILE = OUTPUT_DIRECTORY / "dublin_postal_districts.json"
CSV_FILE = OUTPUT_DIRECTORY / "dublin_postal_districts.csv"
EXPECTED_DISTRICT_COUNT = 22
REQUEST_TIMEOUT_SECONDS = 20

# These patterns help to find district headings and remove extra words.
DISTRICT_HEADING_PATTERN = re.compile(
    r"^Dublin\s+(?:\d+|6\s+West)\s+\((D(?:\d+|6W))\)$",
    re.IGNORECASE,
)
PARENTHETICAL_TEXT_PATTERN = re.compile(r"\s*\([^)]*\)")
AREA_QUALIFIER_PATTERN = re.compile(
    r"^(?:most\s+of|parts?\s+of|central|lower|upper)\s+",
    re.IGNORECASE,
)


class ScrapingError(RuntimeError):
    """Used when the program cannot find the expected data on the webpage."""


def download_webpage() -> str:
    """Download the HTML from the Wikipedia page."""
    response = requests.get(
        SOURCE_URL,
        headers={
            "User-Agent": (
                "DublinPostalDistrictAssignment/1.0 "
                "(educational web-scraping exercise)"
            )
        },
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    # Stop here and show an error if the webpage could not be downloaded.
    response.raise_for_status()
    return response.text


def find_description_paragraph(heading: Tag) -> Tag:
    """Find the paragraph that comes after a district heading."""
    paragraph = heading.find_next("p")

    if paragraph is None or not paragraph.get_text(" ", strip=True):
        raise ScrapingError(
            f"No description paragraph found after heading '{heading.get_text(strip=True)}'."
        )

    return paragraph


def first_sentence(text: str) -> str:
    """Return only the first sentence from a district description."""
    return re.split(r"\.\s+(?=[A-Z])", text, maxsplit=1)[0].rstrip(". ")


def extract_area_list_text(description: str) -> str:
    """Take the part of the sentence that contains the area names."""
    sentence = first_sentence(description)
    lowered_sentence = sentence.lower()

    # The Wikipedia paragraphs use different words before listing the areas.
    list_markers = (" including ", " areas around ", " areas such as ", " includes ")
    marker_position = -1
    selected_marker = ""

    for marker in list_markers:
        position = lowered_sentence.find(marker)
        if position >= 0:
            marker_position = position
            selected_marker = marker
            break

    if marker_position < 0:
        raise ScrapingError(f"Could not identify an area list in: {description}")

    area_text = sentence[marker_position + len(selected_marker) :]
    area_text = re.split(
        r"\s+and\s+contains\s+",
        area_text,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0]

    return area_text.strip(" .")


def clean_area_name(area_name: str) -> str:
    """Remove extra words and leave only the area name."""
    area_name = PARENTHETICAL_TEXT_PATTERN.sub("", area_name)
    area_name = AREA_QUALIFIER_PATTERN.sub("", area_name.strip())
    area_name = re.sub(r"^the\s+", "", area_name)
    area_name = re.sub(
        r"\s+(?:east|west)\s+of\s+.+$",
        "",
        area_name,
        flags=re.IGNORECASE,
    )
    area_name = re.sub(r"\s+areas?$", "", area_name, flags=re.IGNORECASE)
    return area_name.strip(" .")


def parse_areas(description: str) -> list[str]:
    """Turn one district description into a list of area names."""
    area_text = extract_area_list_text(description)
    area_text = PARENTHETICAL_TEXT_PATTERN.sub("", area_text)
    raw_areas = re.split(r",|\s+and\s+", area_text)

    areas: list[str] = []
    for raw_area in raw_areas:
        area = clean_area_name(raw_area)
        # Do not add empty names or the same area twice.
        if area and area not in areas:
            areas.append(area)

    if not areas:
        raise ScrapingError(f"No area names could be parsed from: {description}")

    return areas


def add_additional_areas(description: str, areas: list[str]) -> None:
    """Add names from an 'also covers' sentence when one is present."""
    match = re.search(
        r"\balso covers\s+(.+?)\.",
        description,
        flags=re.IGNORECASE,
    )

    if match is None:
        return

    additional_text = PARENTHETICAL_TEXT_PATTERN.sub("", match.group(1))
    for raw_area in re.split(r",|\s+and\s+", additional_text):
        area = clean_area_name(raw_area)
        if area and area not in areas:
            areas.append(area)


def scrape_postal_districts(html: str) -> dict[str, list[str]]:
    """Find all district codes and area names in the downloaded HTML."""
    soup = BeautifulSoup(html, "html.parser")
    districts: dict[str, list[str]] = {}

    for heading in soup.find_all("h2"):
        heading_text = heading.get_text(" ", strip=True)
        match = DISTRICT_HEADING_PATTERN.fullmatch(heading_text)

        if match is None:
            continue

        district_code = match.group(1).upper()
        paragraph = find_description_paragraph(heading)

        # Citation numbers such as [1] are not part of the area names.
        for citation in paragraph.select("sup.reference"):
            citation.decompose()

        description = paragraph.get_text(" ", strip=True)
        areas = parse_areas(description)
        add_additional_areas(description, areas)
        districts[district_code] = areas

    # This check warns us if Wikipedia changes its page layout.
    if len(districts) != EXPECTED_DISTRICT_COUNT:
        raise ScrapingError(
            f"Expected {EXPECTED_DISTRICT_COUNT} districts but found {len(districts)}. "
            "The webpage structure may have changed."
        )

    return districts


def save_json(districts: dict[str, list[str]]) -> None:
    """Save the district dictionary in a JSON file."""
    with JSON_FILE.open("w", encoding="utf-8") as json_file:
        json.dump(districts, json_file, ensure_ascii=False, indent=4)
        json_file.write("\n")


def load_json() -> dict[str, list[str]]:
    """Read the JSON file and check that its data has the correct format."""
    with JSON_FILE.open("r", encoding="utf-8") as json_file:
        data: Any = json.load(json_file)

    if not isinstance(data, dict):
        raise ScrapingError("The JSON root must be an object.")

    validated_data: dict[str, list[str]] = {}
    for district_code, areas in data.items():
        if not isinstance(district_code, str) or not isinstance(areas, list):
            raise ScrapingError("The JSON file has an invalid district entry.")
        if not all(isinstance(area, str) for area in areas):
            raise ScrapingError(f"Invalid area list for {district_code}.")
        validated_data[district_code] = areas

    return validated_data


def save_csv(districts: dict[str, list[str]]) -> None:
    """Save each district and area as one row in the CSV file."""
    with CSV_FILE.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=["district_code", "area_name"],
        )
        writer.writeheader()

        for district_code, areas in districts.items():
            for area_name in areas:
                writer.writerow(
                    {
                        "district_code": district_code,
                        "area_name": area_name,
                    }
                )


def display_csv() -> int:
    """Read the CSV file and print all its rows in the terminal."""
    with CSV_FILE.open("r", encoding="utf-8", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))

    print()
    print("DUBLIN POSTAL DISTRICTS")
    print("=" * 48)
    print(f"{'District':<12}{'Area'}")
    print("-" * 48)

    for row in rows:
        print(f"{row['district_code']:<12}{row['area_name']}")

    print("=" * 48)
    print(f"Displayed {len(rows)} area records from {CSV_FILE.name}.")
    return len(rows)


def main() -> None:
    # Step 1: download and scrape the webpage.
    print(f"Downloading data from {SOURCE_URL}")
    html = download_webpage()
    districts = scrape_postal_districts(html)

    # Step 2: save the scraped dictionary as JSON.
    save_json(districts)
    print(f"Saved {len(districts)} districts to {JSON_FILE.name}.")

    # Step 3: read the JSON and use it to create the CSV file.
    districts_from_json = load_json()
    save_csv(districts_from_json)
    print(f"Converted JSON data to {CSV_FILE.name}.")

    # Step 4: read the CSV again and show all the data in the terminal.
    display_csv()


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as error:
        print(f"Unable to download the webpage: {error}", file=sys.stderr)
        sys.exit(1)
    except (ScrapingError, OSError, json.JSONDecodeError) as error:
        print(f"Unable to process the postal district data: {error}", file=sys.stderr)
        sys.exit(1)
