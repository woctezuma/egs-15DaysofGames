"""Utilities for downloading data from the Epic Games Store GraphQL API."""

import requests

from src.log_utils import get_logger

logger = get_logger(__name__)


def get_egs_url() -> str:
    """Get the EGS GraphQL API endpoint URL.

    Returns:
        The GraphQL API URL string.
    """
    return "https://graphql.epicgames.com/ue/graphql"


def get_default_params() -> dict:
    """Get default query parameters for the EGS API.

    Returns:
        Dictionary with default category and count parameters.
    """
    params = {
        "category": '"games"',
        "count": 40,
    }
    return params


def get_egs_query(cursor: int = 0, step: int | None = None, include_dlc: bool = False) -> str:
    """Build a GraphQL query string for fetching store data.

    Args:
        cursor: Starting index for pagination.
        step: Number of items to fetch. Defaults to the default count.
        include_dlc: Whether to include DLC in the search.

    Returns:
        Complete GraphQL query string.
    """
    params = get_default_params()

    if step is None:
        step = params["count"]

    category_str = "" if include_dlc else f"category: {params['category']}, "

    prefix = "{Catalog {searchStore"
    param_str = f"({category_str}count: {step}, start: {cursor})"

    promo_template = "{promotionalOffers {startDate endDate discountSetting {discountType discountPercentage} } }"
    current_promo = f"promotionalOffers {promo_template}"
    upcoming_promo = f"upcomingPromotionalOffers {promo_template}"
    promo_str = "promotions {" + f"{current_promo} {upcoming_promo}" + "}"

    paging_str = "paging {count total}"
    element_str = "elements {" + f"title {promo_str}" + "}"

    content_str = "{" + f"{paging_str} {element_str}" + "}"
    suffix = "}}"

    query = prefix + param_str + content_str + suffix
    return query


def download_store_data(
    cursor: int = 0,
    step: int | None = None,
    include_dlc: bool = False,
    auth_code: str | None = None,
    num_retries_left: int = 3,
    verbose: bool = True,
) -> dict:
    """Download store data from the EGS GraphQL API.

    Args:
        cursor: Starting index for pagination.
        step: Number of items to fetch per request.
        include_dlc: Whether to include DLC in results.
        auth_code: Optional authorization code for authenticated requests.
        num_retries_left: Number of retries remaining on failure.
        verbose: Whether to log progress information.

    Returns:
        Dictionary containing the store data response.
    """
    if verbose:
        logger.info("Cursor = %d ; step = %s", cursor, step)

    json_data = {
        "query": get_egs_query(cursor=cursor, step=step, include_dlc=include_dlc),
    }

    if auth_code is not None:
        logger.warning(
            "Authorization Code is directly used, without any Access Token. "
            "If possible, find a better way.",
        )
        json_data["code"] = auth_code

    r = requests.post(
        url=get_egs_url(),
        json=json_data,
    )

    if verbose:
        logger.info("Status code = %d", r.status_code)

    if r.ok:
        data = r.json()
        try:
            store_data = data["data"]["Catalog"]["searchStore"]
        except TypeError:
            if num_retries_left == 0:
                store_data = {}
            else:
                logger.info("Retrying the download. %d attempts left.", num_retries_left)
                store_data = download_store_data(
                    cursor=cursor,
                    step=step,
                    include_dlc=include_dlc,
                    auth_code=auth_code,
                    num_retries_left=num_retries_left - 1,
                    verbose=verbose,
                )
    else:
        store_data = {}

    return store_data


if __name__ == "__main__":
    store_data = download_store_data(cursor=50, step=10)
