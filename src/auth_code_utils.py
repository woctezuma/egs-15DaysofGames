"""Utilities for obtaining Epic Games Store authorization codes."""

import requests

from src.io_utils import get_epic_cookie_file_name, load_epic_cookie_from_disk
from src.log_utils import get_logger

logger = get_logger(__name__)


def get_egs_auth_url() -> str:
    """Get the EGS authentication redirect URL.

    Returns:
        The authentication URL string.
    """
    url = "https://www.epicgames.com/id/api/redirect"
    return url


def get_auth_client() -> dict[str, str | None]:
    """Get the default GraphQL website auth client credentials.

    Returns:
        Dictionary with name, id, and secret (None for public client).
    """
    auth_client = {
        "name": "graphqlWebsite",
        "id": "319e1527d0be4457a1067829fc0ad86e",
        "secret": None,
    }

    return auth_client


def get_url_to_visit_for_auth_code(client_id: str | None = None, verbose: bool = True) -> str:
    """Build the URL to visit in a browser to obtain an authorization code.

    Args:
        client_id: The auth client ID. Defaults to the GraphQL website client.
        verbose: Whether to log the URL.

    Returns:
        Full URL with client ID and response type parameters.
    """
    url = get_egs_auth_url()

    if client_id is None:
        client = get_auth_client()
        client_id = client["id"]

    full_url = f"{url}?clientId={client_id}&responseType=code"

    if verbose:
        logger.info("Please visit %s in a web-browser to find `authorizationCode`.", full_url)

    return full_url


def get_authorization_code(
    client_id: str | None = None,
    cookie_fname: str | None = None,
    verbose: bool = True,
) -> str:
    """Retrieve an authorization code using stored cookies.

    Args:
        client_id: The auth client ID.
        cookie_fname: Path to the cookie file.
        verbose: Whether to log progress.

    Returns:
        The authorization code, or empty string if not found.
    """
    full_url = get_url_to_visit_for_auth_code(client_id=client_id, verbose=verbose)
    cookies = load_epic_cookie_from_disk(fname=cookie_fname)

    if len(cookies) > 0:
        r = requests.get(url=full_url, cookies=cookies)
    else:
        r = requests.get(url=full_url)
    r.raise_for_status()

    data = r.json()

    try:
        code = data["authorizationCode"]
        if code is None:
            code = ""
    except KeyError:
        code = ""

    if verbose:
        logger.info("Authorization code: %s (automatically retrieved)", code)

    return code


if __name__ == "__main__":
    parent_dir = "../"
    cookie_name = parent_dir + get_epic_cookie_file_name()

    authorization_code = get_authorization_code(cookie_fname=cookie_name, verbose=True)
