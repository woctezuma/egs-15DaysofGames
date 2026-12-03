# EGS: 15 Days of Games

[![Build status with Github Action][build-image-action]][build-action]
[![Code coverage][codecov-image]][codecov]
[![Code Quality][codacy-image]][codacy]

This repository contains Python code to data-mine the 15 Days of (free) Games at the Epic Games Store (EGS).

## Requirements

-   Install the latest version of [Python 3.X][python-download-url].
-   Install the required packages:

```bash
pip install -r requirements.txt
```

## Usage

### Command-Line Interface (CLI)

A unified CLI is available via `cli.py`:

```bash
# Download all promotions data
python cli.py download --include-dlc -o data/promos.json

# Filter and display upcoming promotions
python cli.py filter

# Show current promotions instead of upcoming
python cli.py filter --current

# Check authentication status
python cli.py auth --client launcherAppClient2

# Suppress verbose output
python cli.py download -q
```

### Legacy Scripts

The original scripts are still available as thin wrappers around the CLI:

```bash
# Download data of upcoming promotions
python download_data.py

# Filter promotions to focus on potential free games
python filter_promotions.py

# Check authentication (work-in-progress)
python check_auth.py
```

### Work-In-Progress: Authentication

(Optional) To receive an Access Token for different Auth Clients, with or without an authorization code:

```bash
python check_auth.py
```

NB: cookie information is required to be able to receive a temporary authorization code from within Python.

<details><summary>How to fill-in your cookie information</summary>
<p>

1. Make sure you are connected to your [Epic Games][epic-games-store-login] account,<br/>
2. Visit [`epicgames.com/id/api/`][egs-cookie] to trigger the creation of a cookie value for `EPIC_BEARER_TOKEN`,<br/>
3. Press `<Shift-F9>` in your web browser to access the storage section of the developer tools,<br/>
4. Use the filtering option to find the cookie value for `EPIC_BEARER_TOKEN`,<br/>
5. Copy-paste this cookie value into a new file called `data/personal_info.json`:<br/>

```json
{
  "EPIC_BEARER_TOKEN": "PASTE_YOUR_COOKIE_VALUE_HERE"
}  
```

</p>
</details>

## Data Format

The downloaded data (`data/promos.json`) is a JSON array of store elements. Each element contains:

```json
{
  "title": "Game Title",
  "promotions": {
    "promotionalOffers": [
      {
        "promotionalOffers": [
          {
            "startDate": "2024-12-15T17:00:00.000Z",
            "endDate": "2024-12-16T17:00:00.000Z",
            "discountSetting": {
              "discountType": "PERCENTAGE",
              "discountPercentage": 0
            }
          }
        ]
      }
    ],
    "upcomingPromotionalOffers": []
  }
}
```

-   `discountPercentage: 0` indicates a **100% discount** (free game).
-   Dates are in ISO 8601 format (UTC).

## Project Structure

```
├── cli.py                  # Unified command-line interface
├── download_data.py        # Legacy: download promotions script
├── filter_promotions.py    # Legacy: filter promotions script
├── check_auth.py           # Legacy: authentication check script
├── tests.py                # Unit tests (with mocked API calls)
├── requirements.txt        # Python dependencies (requests, tqdm)
├── data/                   # Data files (promos.json, auth_clients.json)
└── src/                    # Source modules
    ├── aggregate_utils.py  # Paginated download aggregation
    ├── auth_code_utils.py  # Authorization code retrieval
    ├── auth_token_utils.py # OAuth token management
    ├── auth_utils.py       # High-level auth flows
    ├── download_utils.py   # GraphQL API queries
    ├── filter_utils.py     # Promotion filtering
    ├── io_utils.py         # File I/O (load/save JSON)
    ├── log_utils.py        # Logging configuration
    ├── print_utils.py      # Formatted output
    ├── search_utils.py     # Title search
    └── sort_utils.py       # Sorting/sanitizing promos
```

## Testing

Run the test suite (external API calls are mocked):

```bash
python tests.py -v
```

## Results

Results are shown [on the Wiki][wiki-results].

A retrospective analysis of the results is conducted [on the homepage of the Wiki][wiki-retrospective-look].

An investigation of the leaks found online is conducted [on the Investigation page of the Wiki][wiki-investigation].

## References

API documentation:

-   [`SD4RK/epicstore_api`][egs-api-python]: a Python wrapper for the EGS API,
-   [`Tectors/EpicGraphql`][egs-api-graphql]: a documentation of GraphQL queries for the EGS API,
-   [`MixV2/EpicResearch`][egs-api-clients]: a documentation of Auth Clients' name, id and secret,
-   [`derrod/legendary`][egs-api-hosts]: a documentation of API hosts, along with access token management in [`api/egs.py`][egs-api-token],
-   [`acidicoala/ScreamDB`][egs-web-app]: a web app to view EGS item ids,

Data leaks:

-   [`egs-datamining`][egs-datamining]: datamining of Epic Games Store (EGS),
-   [`geforce-leak`][geforce-leak]: datamining of Nvidia's GeForce NOW (GFN),

GraphQL advice:

-   A few [pieces of advice][wiki-graphQL] regarding GraphQL.

<!-- Definitions -->

[build-action]: <https://github.com/woctezuma/egs-15DaysofGames/actions>
[build-image-action]: <https://github.com/woctezuma/egs-15DaysofGames/workflows/Python application/badge.svg?branch=main>

[codecov]: <https://codecov.io/gh/woctezuma/egs-15DaysofGames>
[codecov-image]: <https://codecov.io/gh/woctezuma/egs-15DaysofGames/branch/main/graph/badge.svg>

[codacy]: <https://www.codacy.com/gh/woctezuma/egs-15DaysofGames>
[codacy-image]: <https://api.codacy.com/project/badge/Grade/3c06156df0dc4e26956e1dd9c17cb57b>

[python-download-url]: <https://www.python.org/downloads/>
[epic-games-store-login]: <https://www.epicgames.com/login>
[egs-cookie]: < https://www.epicgames.com/id/api/redirect?clientId=319e1527d0be4457a1067829fc0ad86e&responseType=code>

[wiki-results]: <https://github.com/woctezuma/egs-15DaysofGames/wiki/Upcoming-Promotions>
[wiki-graphql]: <https://github.com/woctezuma/egs-15DaysofGames/wiki/GraphQL>
[wiki-retrospective-look]: <https://github.com/woctezuma/egs-15DaysofGames/wiki>
[wiki-investigation]: <https://github.com/woctezuma/egs-15DaysofGames/wiki/Investigation>

[egs-api-python]: <https://github.com/SD4RK/epicstore_api>
[egs-api-graphql]: <https://github.com/Tectors/EpicGraphQL>
[egs-api-clients]: <https://github.com/MixV2/EpicResearch>
[egs-api-hosts]: <https://github.com/derrod/legendary>
[egs-api-token]: <https://github.com/derrod/legendary/blob/master/legendary/api/egs.py>
[egs-web-app]: <https://github.com/acidicoala/ScreamDB>

[egs-datamining]: <https://github.com/woctezuma/egs-datamining>
[geforce-leak]: <https://github.com/woctezuma/geforce-leak>
