"""Utilities for filtering promotional offers from EGS data."""

from src.log_utils import get_logger

logger = get_logger(__name__)


def get_promo_str(check_upcoming_promos: bool) -> str:
    """Get the GraphQL field name for current or upcoming promotions.

    Args:
        check_upcoming_promos: If True, return upcoming promotions field name.

    Returns:
        The GraphQL field name string.
    """
    if check_upcoming_promos:
        promo_str = "upcomingPromotionalOffers"
    else:
        promo_str = "promotionalOffers"
    return promo_str


def is_relevant_promo(element: dict[str, dict], check_upcoming_promos: bool) -> bool:
    """Check if an element has relevant promotional offers.

    Args:
        element: A store element dictionary with a 'promotions' key.
        check_upcoming_promos: Whether to check upcoming vs current promotions.

    Returns:
        True if the element has non-empty promotional offers.
    """
    promo_str = get_promo_str(check_upcoming_promos)
    flag = (
        element["promotions"] is not None
        and promo_str in element["promotions"]
        and len(element["promotions"][promo_str]) > 0
    )

    return flag


def has_current_promo(element: dict[str, dict]) -> bool:
    """Check if an element has current (active) promotions.

    Args:
        element: A store element dictionary.

    Returns:
        True if the element has current promotions.
    """
    return is_relevant_promo(element, check_upcoming_promos=False)


def has_upcoming_promo(element: dict[str, dict]) -> bool:
    """Check if an element has upcoming promotions.

    Args:
        element: A store element dictionary.

    Returns:
        True if the element has upcoming promotions.
    """
    return is_relevant_promo(element, check_upcoming_promos=True)


def filter_promos(promos: list[dict], check_upcoming_promos: bool = True) -> list[dict]:
    """Filter a list of promotions to only those with relevant offers.

    Args:
        promos: List of store element dictionaries.
        check_upcoming_promos: Whether to filter for upcoming promotions.

    Returns:
        Filtered list of elements with relevant promotions.
    """
    filtered_promos = [e for e in promos if is_relevant_promo(e, check_upcoming_promos)]
    logger.info("Filtered %d promotions from %d total", len(filtered_promos), len(promos))

    return filtered_promos
