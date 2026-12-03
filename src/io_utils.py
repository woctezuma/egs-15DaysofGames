"""Utilities for file I/O operations (loading/saving JSON data)."""

import json
from pathlib import Path

from src.log_utils import get_logger

logger = get_logger(__name__)


def get_output_filename() -> str:
    """Get the default output filename for promotions data.

    Returns:
        Path to the promotions JSON file.
    """
    fname = "data/promos.json"
    return fname


def load_promos(fname: str | None = None) -> list[dict]:
    """Load promotions data from a JSON file.

    Args:
        fname: Path to the JSON file. Defaults to the standard output filename.

    Returns:
        List of promotion dictionaries.
    """
    if fname is None:
        fname = get_output_filename()

    with Path(fname).open(encoding="utf8") as f:
        data = json.load(f)

    return data


def save_promos(data: list[dict], fname: str | None = None) -> None:
    """Save promotions data to a JSON file.

    Args:
        data: List of promotion dictionaries to save.
        fname: Path to the JSON file. Defaults to the standard output filename.
    """
    if fname is None:
        fname = get_output_filename()

    with Path(fname).open("w", encoding="utf8") as f:
        json.dump(data, f)

    logger.info("Saved %d promotions to %s", len(data), fname)


def get_auth_client_filename() -> str:
    """Get the default filename for auth clients data.

    Returns:
        Path to the auth clients JSON file.
    """
    fname = "data/auth_clients.json"
    return fname


def load_auth_clients(fname: str | None = None) -> list[dict[str, str | None]]:
    """Load auth clients data from a JSON file.

    Args:
        fname: Path to the JSON file. Defaults to the standard auth clients filename.

    Returns:
        List of auth client dictionaries.
    """
    if fname is None:
        fname = get_auth_client_filename()

    with Path(fname).open(encoding="utf-8") as f:
        data = json.load(f)

    return data


def load_target_auth_client(
    target_client_name: str = "launcherAppClient2",
    auth_clients_fname: str | None = None,
    verbose: bool = True,
) -> dict[str, str | None]:
    """Load a specific auth client by name from the auth clients file.

    Args:
        target_client_name: Name of the auth client to find.
        auth_clients_fname: Path to auth clients file.
        verbose: Whether to log the found client.

    Returns:
        Auth client dictionary, or empty dict if not found.
    """
    auth_clients = load_auth_clients(fname=auth_clients_fname)
    relevant_clients = [c for c in auth_clients if c["name"] == target_client_name]

    first_client = relevant_clients[0] if len(relevant_clients) > 0 else {}

    if verbose:
        logger.info("Auth client: %s", first_client)

    return first_client


def get_epic_cookie_file_name() -> str:
    """Get the default filename for the Epic cookie file.

    Returns:
        Path to the personal info JSON file.
    """
    epic_cookie_file_name = "data/personal_info.json"

    return epic_cookie_file_name


def load_epic_cookie_from_disk(fname: str | None = None) -> dict[str, str]:
    """Load Epic Games cookie from a JSON file.

    Args:
        fname: Path to the cookie file. Defaults to the standard cookie filename.

    Returns:
        Cookie dictionary, or empty dict if file not found.
    """
    if fname is None:
        fname = get_epic_cookie_file_name()

    try:
        with Path(fname).open(encoding="utf-8") as f:
            cookie = json.load(f)
    except FileNotFoundError:
        cookie = {}

    return cookie


if __name__ == "__main__":
    fname = get_output_filename()
    logger.info("Output filename: %s", fname)
