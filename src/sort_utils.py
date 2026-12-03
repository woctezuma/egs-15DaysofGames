"""Utilities for sorting and sanitizing promotional data."""

from src.filter_utils import get_promo_str
from src.log_utils import get_logger

logger = get_logger(__name__)


def sanitize_promos(promos: list[dict]) -> list[dict]:
    """Replace None date values with 'N/A' in promotional offers.

    Args:
        promos: List of store element dictionaries.

    Returns:
        Sanitized list with None dates replaced by 'N/A'.
    """
    sanitized_promos = []

    for e in promos:
        for s in e["promotions"]:
            if len(e["promotions"][s]) == 0:
                continue
            for date_bound in ["endDate", "startDate"]:
                for i, promotional_offer in enumerate(
                    e["promotions"][s][0]["promotionalOffers"],
                ):
                    if promotional_offer[date_bound] is None:
                        e["promotions"][s][0]["promotionalOffers"][i][
                            date_bound
                        ] = "N/A"
        sanitized_promos.append(e)

    return sanitized_promos


def get_sorted_promos(promos: list[dict], check_upcoming_promos: bool) -> list[dict]:
    """Sort promotions by start and end dates.

    Args:
        promos: List of store element dictionaries.
        check_upcoming_promos: Whether to sort upcoming or current promotions.

    Returns:
        Sorted list of promotions.
    """
    promo_str = get_promo_str(check_upcoming_promos)

    sanitized_promos = sanitize_promos(promos)

    sorted_promos = sorted(
        sanitized_promos,
        key=lambda x: (
            x["promotions"][promo_str][0]["promotionalOffers"][0]["endDate"],
            x["promotions"][promo_str][0]["promotionalOffers"][0]["startDate"],
        ),
    )
    return sorted_promos
