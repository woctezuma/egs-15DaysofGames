"""Utilities for formatting and printing promotional data."""

from src.filter_utils import get_promo_str
from src.log_utils import get_logger
from src.sort_utils import get_sorted_promos

logger = get_logger(__name__)


def get_meta_data(element: dict[str, dict], check_upcoming_promos: bool) -> list[dict]:
    """Extract metadata from a promotional element.

    Args:
        element: A store element dictionary.
        check_upcoming_promos: Whether to get upcoming or current promo metadata.

    Returns:
        List of promotional offer metadata dictionaries.
    """
    promo_str = get_promo_str(check_upcoming_promos)
    meta_data = element["promotions"][promo_str][0]["promotionalOffers"]

    return meta_data


def trim_date(date_str: str) -> str:
    """Format an ISO date string into a compact readable format.

    Args:
        date_str: ISO 8601 date string.

    Returns:
        Formatted string like '2021-12-18 @ 16h'.
    """
    return f"{extract_day(date_str)} @ {extract_hour(date_str)}h"


def extract_hour(date_str: str) -> str:
    """Extract the hour from an ISO date string.

    Args:
        date_str: ISO 8601 date string.

    Returns:
        Two-digit hour string.
    """
    return date_str[11:13]


def extract_day(date_str: str) -> str:
    """Extract the date part from an ISO date string.

    Args:
        date_str: ISO 8601 date string.

    Returns:
        Date string in YYYY-MM-DD format.
    """
    return date_str[:10]


def to_discount_value(price_multiplier_in_percent: int) -> int:
    """Convert a price multiplier percentage to a discount value.

    Args:
        price_multiplier_in_percent: Price as percentage of original.

    Returns:
        Discount percentage (100 - multiplier).
    """
    discount_value = 100 - price_multiplier_in_percent
    return discount_value


def to_discount_symbol(discount_type: str) -> str:
    """Get the display symbol for a discount type.

    Args:
        discount_type: The discount type string from the API.

    Returns:
        '%' for PERCENTAGE, '???' otherwise.
    """
    discount_symbol = "%" if discount_type == "PERCENTAGE" else "???"
    return discount_symbol


def print_promos(
    filtered_promos: list[dict],
    check_upcoming_promos: bool = True,
) -> bool:
    """Print formatted promotional offers to stdout.

    Args:
        filtered_promos: List of filtered promotional elements.
        check_upcoming_promos: Whether to display upcoming or current promos.

    Returns:
        True when printing is complete.
    """
    for e in get_sorted_promos(filtered_promos, check_upcoming_promos):
        name = e["title"]
        meta_data = get_meta_data(e, check_upcoming_promos)

        for promotional_offer in meta_data:
            start_date = trim_date(promotional_offer["startDate"])
            end_date = trim_date(promotional_offer["endDate"])
            discount = to_discount_value(
                promotional_offer["discountSetting"]["discountPercentage"],
            )
            symbol = to_discount_symbol(
                promotional_offer["discountSetting"]["discountType"],
            )

            logger.info(
                "- [ %3d%s off ] %s -> %s : %s",
                discount,
                symbol,
                start_date,
                end_date,
                name,
            )

    return True
