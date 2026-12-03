"""High-level utilities for Epic Games Store authentication flows."""

import requests

from src.auth_code_utils import get_authorization_code, get_url_to_visit_for_auth_code
from src.auth_token_utils import (
    get_access_token_with_authorization_code,
    get_access_token_with_client_credentials,
    get_oauth_headers,
)
from src.download_utils import get_egs_url
from src.io_utils import (
    get_auth_client_filename,
    get_epic_cookie_file_name,
    load_target_auth_client,
)
from src.log_utils import get_logger

logger = get_logger(__name__)


def get_token(
    client: dict[str, str | None],
    authorization_code: str = "",
    rely_on_oauth_basic: bool = False,
    ask_for_long_token: bool = False,
    verbose: bool = True,
) -> str | None:
    """Get an access token for the given auth client.

    Args:
        client: Auth client dictionary with id and secret.
        authorization_code: Optional authorization code for user auth.
        rely_on_oauth_basic: Whether to use HTTP Basic auth.
        ask_for_long_token: Whether to request a long-lived token.
        verbose: Whether to log progress.

    Returns:
        Access token string, or None if unavailable.
    """
    if client["secret"] is None:
        if verbose:
            logger.info("No access token, because the client secret is unknown.")
        access_token = None
    else:
        if len(authorization_code) == 0:
            if verbose:
                logger.info("Using client credentials.")
            access_token = get_access_token_with_client_credentials(
                client["id"],
                client["secret"],
                rely_on_oauth_basic=rely_on_oauth_basic,
                ask_for_long_token=ask_for_long_token,
                verbose=verbose,
            )
        else:
            if verbose:
                logger.info("Using authorization code.")
            access_token = get_access_token_with_authorization_code(
                client["id"],
                client["secret"],
                authorization_code=authorization_code,
                rely_on_oauth_basic=rely_on_oauth_basic,
                ask_for_long_token=ask_for_long_token,
                verbose=verbose,
            )
    return access_token


def get_headers(access_token: str | None = "") -> dict[str, str]:
    """Build HTTP headers, optionally including an access token.

    Args:
        access_token: The access token, or None/empty to omit auth.

    Returns:
        Dictionary of HTTP headers.
    """
    if access_token is None:
        access_token = ""

    headers = get_oauth_headers(access_token)
    if len(access_token) == 0:
        del headers["Authorization"]

    return headers


def get_cookies(
    authorization_code: str | None,
    access_token: str | None,
    verbose: bool = True,
) -> dict[str, str]:
    """Build cookies dictionary for EGS requests.

    Args:
        authorization_code: Optional authorization code.
        access_token: Optional access token.
        verbose: Whether to log which credential is used.

    Returns:
        Cookies dictionary with EPIC_BEARER_TOKEN if available.
    """
    if access_token is None or len(access_token) == 0:
        if authorization_code is None or len(authorization_code) == 0:
            cookies = {}
        else:
            cookies = {"EPIC_BEARER_TOKEN": authorization_code}
            if verbose:
                logger.info("Using authorization code in a cookie field.")
    else:
        cookies = {"EPIC_BEARER_TOKEN": access_token}
        if verbose:
            logger.info("Using access token in a cookie field.")

    return cookies


def get_simple_json_query() -> dict[str, str]:
    """Get a simple GraphQL query for testing authentication.

    Returns:
        Dictionary with a GraphQL query string.
    """
    json_query = {
        "query": "{ Catalog { searchStore(count:3, start: 0) { paging {total} elements {title} } } }",
    }

    return json_query


def query_graphql_while_auth(
    target_client_name: str = "launcherAppClient2",
    rely_on_oauth_basic: bool = False,
    ask_for_long_token: bool = True,
    authorization_code: str = "",
    auth_clients_fname: str | None = None,
    verbose: bool = True,
) -> dict:
    """Query the EGS GraphQL API with authentication.

    Args:
        target_client_name: Name of the auth client to use.
        rely_on_oauth_basic: Whether to use HTTP Basic auth.
        ask_for_long_token: Whether to request a long-lived token.
        authorization_code: Optional authorization code.
        auth_clients_fname: Path to auth clients file.
        verbose: Whether to log details.

    Returns:
        The JSON response dictionary from the API.
    """
    client = load_target_auth_client(
        target_client_name,
        auth_clients_fname=auth_clients_fname,
        verbose=verbose,
    )

    _ = get_url_to_visit_for_auth_code(client["id"], verbose=verbose)

    access_token = get_token(
        client,
        authorization_code=authorization_code,
        rely_on_oauth_basic=rely_on_oauth_basic,
        ask_for_long_token=ask_for_long_token,
        verbose=verbose,
    )

    r = requests.post(
        url=get_egs_url(),
        json=get_simple_json_query(),
        headers=get_headers(access_token),
        cookies=get_cookies(authorization_code, access_token, verbose=verbose),
    )

    if r.ok:
        data = r.json()
    else:
        logger.warning("GraphQL request failed with status: %d", r.status_code)
        data = {}

    if verbose:
        logger.info("Response: %s", data)

    return data


if __name__ == "__main__":
    parent_dir = "../"
    cookie_name = parent_dir + get_epic_cookie_file_name()
    auth_clients_fname = parent_dir + get_auth_client_filename()
    verbose = True

    target_client_name = "launcherAppClient2"
    rely_on_oauth_basic = False
    ask_for_long_token = True
    authorization_code = get_authorization_code(
        cookie_fname=cookie_name,
        verbose=verbose,
    )

    data = query_graphql_while_auth(
        target_client_name=target_client_name,
        rely_on_oauth_basic=rely_on_oauth_basic,
        ask_for_long_token=ask_for_long_token,
        authorization_code=authorization_code,
        auth_clients_fname=auth_clients_fname,
        verbose=verbose,
    )
