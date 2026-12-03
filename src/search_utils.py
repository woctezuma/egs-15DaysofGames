"""Utilities for searching game titles in promotional data."""

import re

from src.log_utils import get_logger

logger = get_logger(__name__)


def find_title(promos: list[dict], target_game_name: str, verbose: bool = True) -> dict | None:
    """Search for the first match of a game title (case-insensitive).

    Args:
        promos: List of store element dictionaries.
        target_game_name: Game title to search for.
        verbose: Whether to log the result.

    Returns:
        The first matching element, or None if no match found.
    """
    target_game_name_lowercase = target_game_name.lower()

    result = None

    for e in promos:
        if target_game_name_lowercase in e["title"].lower():
            result = e
            break

    if verbose:
        logger.info("Found: %s", result)

    return result


def find_title_regex(
    promos: list[dict],
    target_game_name: str,
    verbose: bool = True,
) -> list[dict]:
    """Regex search for all matches of a game title (case-insensitive).

    Args:
        promos: List of store element dictionaries.
        target_game_name: Regex pattern to search for in titles.
        verbose: Whether to log the matches.

    Returns:
        List of all matching elements.
    """
    matches = [
        e
        for e in promos
        if re.search(target_game_name, e["title"], re.IGNORECASE) is not None
    ]

    if verbose:
        logger.info("Matches: %s", matches)

    return matches
