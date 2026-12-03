"""Utilities for aggregating promotional data from multiple API calls."""

from tqdm import tqdm

from src.download_utils import download_store_data, get_default_params
from src.log_utils import get_logger
from src.search_utils import find_title

logger = get_logger(__name__)


def extract_upcoming_promotions(store_data: dict) -> list[dict]:
    """Extract the elements list from store data.

    Args:
        store_data: Store data dictionary from the API.

    Returns:
        List of promotional elements.
    """
    promos = store_data["elements"]
    return promos


def extract_num_promos_from_metadata(store_data: dict) -> int:
    """Extract the total number of promotions from paging metadata.

    Args:
        store_data: Store data dictionary from the API.

    Returns:
        Total number of promotions available.
    """
    total_num_promos = store_data["paging"]["total"]
    return total_num_promos


def download_all_promos(
    include_dlc: bool = False,
    auth_code: str | None = None,
    verbose: bool = True,
) -> list[dict]:
    """Download all promotions by paginating through the EGS API.

    Args:
        include_dlc: Whether to include DLC in the search.
        auth_code: Optional authorization code for authenticated requests.
        verbose: Whether to show progress and log information.

    Returns:
        Complete list of all promotional elements.
    """
    dummy_store_data = download_store_data(
        cursor=0,
        step=1,
        include_dlc=include_dlc,
        auth_code=auth_code,
        verbose=verbose,
    )
    total_num_promos = extract_num_promos_from_metadata(dummy_store_data)

    if verbose:
        logger.info("#promotions = %d", total_num_promos)

    params = get_default_params()
    step = params["count"]

    all_promos = []

    cursors = range(0, total_num_promos, step)
    for cursor in tqdm(cursors, desc="Downloading promos", disable=not verbose):
        store_data = download_store_data(
            cursor=cursor,
            step=step,
            include_dlc=include_dlc,
            auth_code=auth_code,
            verbose=verbose,
        )
        promos = extract_upcoming_promotions(store_data)

        all_promos += promos

    return all_promos


if __name__ == "__main__":
    store_data = download_store_data(cursor=1000)
    promos = extract_upcoming_promotions(store_data)

    target_game_name = "Prey"
    element = find_title(promos, target_game_name, verbose=True)
