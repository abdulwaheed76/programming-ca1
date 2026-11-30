"""Collect library member details and send them to the TCP server."""

from __future__ import annotations

import json
import os
import re
import socket
import struct
import sys
from collections.abc import Callable
from typing import Any


# Use the same maximum message size as the server.
MAX_MESSAGE_SIZE = 64 * 1024
SERVER_TIMEOUT_SECONDS = 20
PHONE_PATTERN = re.compile(r"^\+?[0-9][0-9 ()-]{6,19}$")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ProtocolError(ValueError):
    """Used when the server sends a message in the wrong format."""


def receive_exact(connection: socket.socket, byte_count: int) -> bytes:
    chunks = bytearray()

    while len(chunks) < byte_count:
        chunk = connection.recv(byte_count - len(chunks))
        if not chunk:
            raise ConnectionError("The server closed the connection unexpectedly.")
        chunks.extend(chunk)

    return bytes(chunks)


def receive_message(connection: socket.socket) -> dict[str, Any]:
    # Read the first four bytes to find the size of the JSON response.
    header = receive_exact(connection, 4)
    message_size = struct.unpack("!I", header)[0]

    if message_size == 0 or message_size > MAX_MESSAGE_SIZE:
        raise ProtocolError("The server sent an invalid message size.")

    raw_message = receive_exact(connection, message_size)

    try:
        message = json.loads(raw_message.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ProtocolError("The server response is not valid JSON.") from error

    if not isinstance(message, dict):
        raise ProtocolError("The server response must be a JSON object.")

    return message


def send_message(connection: socket.socket, message: dict[str, Any]) -> None:
    payload = json.dumps(message, ensure_ascii=False).encode("utf-8")

    if len(payload) > MAX_MESSAGE_SIZE:
        raise ProtocolError("The registration request is too large.")

    # Put the message size first so the server knows how much data to read.
    connection.sendall(struct.pack("!I", len(payload)) + payload)


def prompt_for_text(
    label: str,
    minimum_length: int,
    maximum_length: int,
    validator: Callable[[str], bool] | None = None,
    validation_message: str = "",
) -> str:
    while True:
        value = " ".join(input(f"{label}: ").split())

        if not minimum_length <= len(value) <= maximum_length:
            print(
                f"{label} must contain between {minimum_length} "
                f"and {maximum_length} characters."
            )
            continue

        if validator is not None and not validator(value):
            print(validation_message)
            continue

        return value


def prompt_for_membership_duration() -> int:
    while True:
        value = input("Membership duration (6 or 12 months): ").strip()

        if value in {"6", "12"}:
            return int(value)

        print("Please enter either 6 or 12.")


def collect_registration() -> dict[str, Any]:
    print("=" * 60)
    print("ONLINE LIBRARY REGISTRATION")
    print("=" * 60)

    # Check the input here so the user can correct mistakes before sending it.
    return {
        "full_name": prompt_for_text("Full name", 2, 100),
        "residential_address": prompt_for_text(
            "Residential address",
            5,
            250,
        ),
        "contact_number": prompt_for_text(
            "Contact number",
            7,
            20,
            lambda value: PHONE_PATTERN.fullmatch(value) is not None,
            "Enter a valid contact number using digits, spaces, +, - or parentheses.",
        ),
        "email_address": prompt_for_text(
            "Email address",
            5,
            254,
            lambda value: EMAIL_PATTERN.fullmatch(value) is not None,
            "Enter a valid email address.",
        ).lower(),
        "membership_duration_months": prompt_for_membership_duration(),
    }


def read_server_port() -> int:
    raw_port = os.getenv("LIBRARY_SERVER_PORT", "5050")

    try:
        port = int(raw_port)
    except ValueError as error:
        raise ValueError("LIBRARY_SERVER_PORT must be a number.") from error

    if not 1 <= port <= 65535:
        raise ValueError("LIBRARY_SERVER_PORT must be between 1 and 65535.")

    return port


def register_member() -> None:
    # Read the server address from the environment settings.
    host = os.getenv("LIBRARY_SERVER_HOST", "127.0.0.1")
    port = read_server_port()
    registration = collect_registration()

    print(f"\nConnecting to library server at {host}:{port}...")

    with socket.create_connection(
        (host, port),
        timeout=SERVER_TIMEOUT_SECONDS,
    ) as connection:
        # The socket closes automatically when this block finishes.
        connection.settimeout(SERVER_TIMEOUT_SECONDS)
        print("Connection established. Sending registration data...")
        send_message(
            connection,
            {"action": "register", "data": registration},
        )
        response = receive_message(connection)

    if response.get("status") != "success":
        error_message = response.get("message", "Registration failed.")
        print(f"\nServer error: {error_message}")
        return

    registration_number = response.get("registration_number")
    membership_duration = response.get("membership_duration_months")

    if not isinstance(registration_number, str):
        raise ProtocolError("The server did not return a registration number.")

    print("\nRegistration completed successfully.")
    print(f"Registration number: {registration_number}")
    print(f"Membership duration: {membership_duration} months")
    print("Keep the registration number for all future interactions.")


if __name__ == "__main__":
    try:
        register_member()
    except KeyboardInterrupt:
        print("\nRegistration cancelled.")
    except (ValueError, ProtocolError, ConnectionError, OSError) as error:
        print(f"\nUnable to complete registration: {error}")
        sys.exit(1)
