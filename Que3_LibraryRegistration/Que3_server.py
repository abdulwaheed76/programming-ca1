"""Receive library registrations from clients and save them in PostgreSQL."""

from __future__ import annotations

import json
import logging
import os
import re
import secrets
import socket
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import Any

try:
    import psycopg
    from psycopg.errors import UniqueViolation
except ModuleNotFoundError as error:
    raise SystemExit(
        "Missing dependency. Run: python3 -m pip install -r requirements.txt"
    ) from error


# Do not accept a message that is too large.
MAX_MESSAGE_SIZE = 64 * 1024
CLIENT_TIMEOUT_SECONDS = 20
MAX_WORKERS = 10
PHONE_PATTERN = re.compile(r"^\+?[0-9][0-9 ()-]{6,19}$")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS library_members (
    id BIGSERIAL PRIMARY KEY,
    registration_number VARCHAR(24) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    residential_address VARCHAR(250) NOT NULL,
    contact_number VARCHAR(20) NOT NULL,
    email_address VARCHAR(254) NOT NULL,
    membership_duration_months SMALLINT NOT NULL
        CHECK (membership_duration_months IN (6, 12)),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

INSERT_MEMBER_SQL = """
INSERT INTO library_members (
    registration_number,
    full_name,
    residential_address,
    contact_number,
    email_address,
    membership_duration_months
)
VALUES (%s, %s, %s, %s, %s, %s);
"""

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
LOGGER = logging.getLogger("library-server")


class ValidationError(ValueError):
    """Used when the client sends invalid registration details."""


class ProtocolError(ValueError):
    """Used when a TCP message has the wrong format."""


def receive_exact(connection: socket.socket, byte_count: int) -> bytes:
    """Keep receiving until all the expected bytes have arrived."""
    chunks = bytearray()

    while len(chunks) < byte_count:
        chunk = connection.recv(byte_count - len(chunks))
        if not chunk:
            raise ConnectionError("The client disconnected before sending all data.")
        chunks.extend(chunk)

    return bytes(chunks)


def receive_message(connection: socket.socket) -> dict[str, Any]:
    """Receive one JSON message from the client."""
    # The first four bytes tell us the size of the JSON message.
    header = receive_exact(connection, 4)
    message_size = struct.unpack("!I", header)[0]

    if message_size == 0 or message_size > MAX_MESSAGE_SIZE:
        raise ProtocolError("Invalid message size.")

    raw_message = receive_exact(connection, message_size)

    try:
        message = json.loads(raw_message.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ProtocolError("Message must contain valid UTF-8 JSON.") from error

    if not isinstance(message, dict):
        raise ProtocolError("The JSON message must be an object.")

    return message


def send_message(connection: socket.socket, message: dict[str, Any]) -> None:
    """Send one JSON message to the client."""
    payload = json.dumps(message, ensure_ascii=False).encode("utf-8")

    if len(payload) > MAX_MESSAGE_SIZE:
        raise ProtocolError("Response is too large.")

    connection.sendall(struct.pack("!I", len(payload)) + payload)


def require_text(
    data: dict[str, Any],
    field: str,
    label: str,
    minimum_length: int,
    maximum_length: int,
) -> str:
    value = data.get(field)

    if not isinstance(value, str):
        raise ValidationError(f"{label} is required.")

    normalized_value = " ".join(value.split())

    if not minimum_length <= len(normalized_value) <= maximum_length:
        raise ValidationError(
            f"{label} must contain between {minimum_length} "
            f"and {maximum_length} characters."
        )

    return normalized_value


def validate_registration(message: dict[str, Any]) -> dict[str, Any]:
    """Check all registration details before saving them."""
    # Check the details again because we cannot always trust client input.
    if message.get("action") != "register":
        raise ValidationError("Unsupported request action.")

    data = message.get("data")
    if not isinstance(data, dict):
        raise ValidationError("Registration data is required.")

    full_name = require_text(data, "full_name", "Full name", 2, 100)
    address = require_text(
        data,
        "residential_address",
        "Residential address",
        5,
        250,
    )
    contact_number = require_text(
        data,
        "contact_number",
        "Contact number",
        7,
        20,
    )
    email_address = require_text(
        data,
        "email_address",
        "Email address",
        5,
        254,
    ).lower()
    membership_duration = data.get("membership_duration_months")

    if not PHONE_PATTERN.fullmatch(contact_number):
        raise ValidationError("Contact number has an invalid format.")

    if not EMAIL_PATTERN.fullmatch(email_address):
        raise ValidationError("Email address has an invalid format.")

    if type(membership_duration) is not int or membership_duration not in (6, 12):
        raise ValidationError("Membership duration must be 6 or 12 months.")

    return {
        "full_name": full_name,
        "residential_address": address,
        "contact_number": contact_number,
        "email_address": email_address,
        "membership_duration_months": membership_duration,
    }


def initialize_database(database_url: str) -> None:
    """Create the member table if it is not already in the database."""
    with psycopg.connect(database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute(CREATE_TABLE_SQL)


def save_member(database_url: str, member: dict[str, Any]) -> str:
    """Save one member and return their new registration number."""
    # Create a random number and let PostgreSQL make sure it is unique.
    for _ in range(3):
        registration_number = f"LIB-{secrets.token_hex(8).upper()}"

        try:
            with psycopg.connect(database_url) as connection:
                with connection.cursor() as cursor:
                    # Pass the values separately to keep the SQL query safe.
                    cursor.execute(
                        INSERT_MEMBER_SQL,
                        (
                            registration_number,
                            member["full_name"],
                            member["residential_address"],
                            member["contact_number"],
                            member["email_address"],
                            member["membership_duration_months"],
                        ),
                    )
            return registration_number
        except UniqueViolation:
            LOGGER.warning("Registration-number collision detected; retrying.")

    raise RuntimeError("Unable to generate a unique registration number.")


def send_error(connection: socket.socket, message: str) -> None:
    try:
        send_message(connection, {"status": "error", "message": message})
    except OSError:
        LOGGER.warning("Client disconnected before the error response was sent.")


def handle_client(
    connection: socket.socket,
    client_address: tuple[str, int],
    database_url: str,
) -> None:
    """Receive and process one client's registration."""
    client_label = f"{client_address[0]}:{client_address[1]}"
    LOGGER.info("Connection established with %s", client_label)

    with connection:
        # Stop waiting if the client takes too long to send its data.
        connection.settimeout(CLIENT_TIMEOUT_SECONDS)

        try:
            message = receive_message(connection)
            member = validate_registration(message)
            registration_number = save_member(database_url, member)
            send_message(
                connection,
                {
                    "status": "success",
                    "registration_number": registration_number,
                    "membership_duration_months": member[
                        "membership_duration_months"
                    ],
                },
            )
            LOGGER.info(
                "Registration %s stored successfully for %s",
                registration_number,
                client_label,
            )
        except ValidationError as error:
            LOGGER.warning("Rejected invalid request from %s", client_label)
            send_error(connection, str(error))
        except (ProtocolError, ConnectionError, socket.timeout) as error:
            LOGGER.warning("Protocol failure from %s: %s", client_label, error)
            send_error(connection, "The request could not be processed.")
        except psycopg.Error:
            LOGGER.exception("Database operation failed for %s", client_label)
            send_error(connection, "The database is temporarily unavailable.")
        except Exception:
            LOGGER.exception("Unexpected server error for %s", client_label)
            send_error(connection, "An unexpected server error occurred.")


def read_server_port() -> int:
    raw_port = os.getenv("LIBRARY_SERVER_PORT", "5050")

    try:
        port = int(raw_port)
    except ValueError as error:
        raise ValueError("LIBRARY_SERVER_PORT must be a number.") from error

    if not 1 <= port <= 65535:
        raise ValueError("LIBRARY_SERVER_PORT must be between 1 and 65535.")

    return port


def run_server() -> None:
    database_url = os.getenv("LIBRARY_DATABASE_URL")
    if not database_url:
        raise ValueError("LIBRARY_DATABASE_URL is not set. See .env.example.")

    host = os.getenv("LIBRARY_SERVER_HOST", "127.0.0.1")
    port = read_server_port()

    initialize_database(database_url)
    LOGGER.info("PostgreSQL database is ready.")

    # The thread pool lets more than one client register at the same time.
    with (
        socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket,
        ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor,
    ):
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((host, port))
        server_socket.listen(20)
        LOGGER.info("TCP server listening on %s:%s", host, port)

        try:
            while True:
                connection, client_address = server_socket.accept()
                # Give each new client connection to an available worker.
                executor.submit(
                    handle_client,
                    connection,
                    client_address,
                    database_url,
                )
        except KeyboardInterrupt:
            LOGGER.info("Server stopped by user.")


if __name__ == "__main__":
    try:
        run_server()
    except (ValueError, OSError, psycopg.Error) as error:
        LOGGER.error("Server could not start: %s", error)
        sys.exit(1)
