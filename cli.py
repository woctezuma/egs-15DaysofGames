"""Command-line interface for the EGS 15 Days of Games data mining tool."""

import argparse
import sys

from src.aggregate_utils import download_all_promos
from src.auth_code_utils import get_authorization_code
from src.auth_utils import query_graphql_while_auth
from src.filter_utils import filter_promos
from src.io_utils import load_promos, save_promos
from src.log_utils import get_logger
from src.print_utils import print_promos

logger = get_logger("egs-cli")


def cmd_download(args: argparse.Namespace) -> int:
    """Download all promotions from the EGS API."""
    all_promos = download_all_promos(
        include_dlc=args.include_dlc,
        auth_code=args.auth_code,
        verbose=not args.quiet,
    )
    save_promos(all_promos, fname=args.output)
    logger.info("Downloaded %d promotions to %s", len(all_promos), args.output)
    return 0


def cmd_filter(args: argparse.Namespace) -> int:
    """Filter and display promotions from a saved file."""
    all_promos = load_promos(fname=args.input)
    check_upcoming = not args.current
    filtered_promos = filter_promos(
        all_promos,
        check_upcoming_promos=check_upcoming,
    )
    print_promos(filtered_promos, check_upcoming_promos=check_upcoming)
    return 0


def cmd_auth(args: argparse.Namespace) -> int:
    """Check authentication by querying the GraphQL API."""
    authorization_code = get_authorization_code(verbose=not args.quiet)
    data = query_graphql_while_auth(
        target_client_name=args.client,
        authorization_code=authorization_code,
        verbose=not args.quiet,
    )
    logger.info("Auth check result keys: %s", list(data.keys()))
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the CLI."""
    parser = argparse.ArgumentParser(
        prog="egs",
        description="Data-mine the 15 Days of (free) Games at the Epic Games Store.",
    )
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress verbose output",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    download_parser = subparsers.add_parser("download", help="Download promotions data")
    download_parser.add_argument(
        "-o", "--output",
        default="data/promos.json",
        help="Output file path (default: data/promos.json)",
    )
    download_parser.add_argument(
        "--include-dlc",
        action="store_true",
        help="Include DLC in the search",
    )
    download_parser.add_argument(
        "--auth-code",
        default=None,
        help="Authorization code for authenticated requests",
    )
    download_parser.set_defaults(func=cmd_download)

    filter_parser = subparsers.add_parser("filter", help="Filter and display promotions")
    filter_parser.add_argument(
        "-i", "--input",
        default="data/promos.json",
        help="Input file path (default: data/promos.json)",
    )
    filter_parser.add_argument(
        "--current",
        action="store_true",
        help="Show current promotions instead of upcoming",
    )
    filter_parser.set_defaults(func=cmd_filter)

    auth_parser = subparsers.add_parser("auth", help="Check authentication status")
    auth_parser.add_argument(
        "--client",
        default="launcherAppClient2",
        help="Auth client name (default: launcherAppClient2)",
    )
    auth_parser.set_defaults(func=cmd_auth)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Main entry point for the CLI.

    Args:
        argv: Command-line arguments. Defaults to sys.argv.

    Returns:
        Exit code (0 for success).
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
