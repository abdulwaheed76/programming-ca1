# Question 4 — Dublin Postal District Scraper

`Que4.py` downloads the Wikipedia page specified in the assignment, extracts
the 22 historic Dublin postal districts and their area names, stores the data
in JSON, reads the JSON to create a CSV file, and finally reads and displays
all CSV records in the terminal.

## Setup and run

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 Que4.py
```

Generated files:

- `dublin_postal_districts.json`
- `dublin_postal_districts.csv`

Place screenshots of the terminal results and the generated files in the
`screenshots/` folder.

## Attribution

- Data source: Wikipedia contributors, “List of Dublin postal districts,”
  <https://en.wikipedia.org/wiki/List_of_Dublin_postal_districts>, accessed
  24 November 2026.
- HTTP client: Requests documentation, <https://requests.readthedocs.io/>.
- HTML parsing: Beautiful Soup documentation,
  <https://www.crummy.com/software/BeautifulSoup/bs4/doc/>.

Wikipedia data is available under the licensing terms stated on the source
page. Include the source URL and access date in the assignment report.
