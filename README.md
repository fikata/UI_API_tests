# Weatherstack API automated tests (pytest + Allure)

This project contains API tests for the Weatherstack endpoints documented at https://weatherstack.com/documentation.

It also includes UI tests (Selenium + Chrome mobile emulation) for Twitch mobile at https://m.twitch.tv using the Page Object pattern.

It uses:
- pytest for test execution
- requests for HTTP calls
- allure-pytest for rich HTML reports

## Prerequisites
- Python 3.9+
- Allure commandline
  - Windows (Chocolatey): `choco install allure`
  - Windows (Scoop): `scoop install allure`
  - Or download from: https://github.com/allure-framework/allure2/releases
- A Weatherstack API key (set `WEATHERSTACK_KEY`)

## Setup
1) Navigate to the project folder (this folder)
```
cd .
```

2) (Optional) Create and activate a virtual environment
```
python -m venv .venv
.venv\Scripts\activate
```

3) Install dependencies
```
pip install -r requirements.txt
```

4) Configure your Weatherstack API key
```
copy .env.template .env
# edit .env and set WEATHERSTACK_KEY
```

## Running tests
Run the whole suite and generate Allure results:
```
pytest
```
Open the temporary Allure report:
```
allure serve allure-results
```
Generate a static report:
```
allure generate allure-results --clean -o allure-report
start allure-report\index.html
```

## Running UI tests (Twitch mobile)
UI tests use Selenium with Chrome mobile emulation and are marked with `@pytest.mark.ui`.

Run only UI tests:
```
pytest -m "ui"
```

Example focused run (the Twitch mobile scenario):
```
pytest tests/ui/test_twitch_mobile.py::TestTwitchMobile::test_twitch_mobile_search_flow -q --alluredir allure-results
```

Environment overrides (optional):
- `MOBILE_DEVICE_NAME` (default: `iPhone X`)
- `HEADLESS` (default: `true`), set to `false` to see the browser
- `CHROME_BIN` to point to a custom Chrome binary

Dependencies needed for UI:
```
pip install -r requirements.txt   # includes selenium and webdriver-manager
```

## Running tests with Docker

You can run the entire suite or just UI tests in Docker using the provided `Dockerfile`.

1) Build the image (run from the project root):
```
docker build -t some-project-tests .
```

2) Run all tests (results saved in `/app/allure-results` inside the container):
```
docker run --rm some-project-tests
```

3) Run only UI tests (pytest marker `ui`):
```
docker run --rm some-project-tests pytest -m "ui" --alluredir allure-results
```

4) Persist Allure results to your host (Windows PowerShell example):
```
docker run --rm -v "${PWD}\allure-results:/app/allure-results" some-project-tests pytest -m "ui" --alluredir allure-results
```
Then open the report locally:
```
allure serve allure-results
```

5) Provide the Weatherstack API key

If your API tests require `WEATHERSTACK_KEY`, pass it in via environment variables:
```
# PowerShell
$env:WEATHERSTACK_KEY="<your-key>"
docker run --rm -e WEATHERSTACK_KEY=$env:WEATHERSTACK_KEY some-project-tests
```

Or use an env file (recommended):
```
# Create a .env file from the template and set WEATHERSTACK_KEY in it
copy .env.template .env

# Use --env-file to load it in the container
docker run --rm --env-file .env some-project-tests
```

Notes:
- The Docker image installs Google Chrome and runs tests headlessly by default.
- You can override UI-related env vars: `HEADLESS=false`, `MOBILE_DEVICE_NAME="iPhone X"` if desired.

## Endpoints & Tests

| Endpoint | Availability | Test File | Test Cases |
|---|---|---|---|
| `/current` | All plans | `tests/weatherstack/test_current.py` | - Validate success by city name<br>- Validate units parameter (`m`, `s`, `f`)<br>- Handle invalid query |
| `/historical` (single date) | Standard+ | `tests/weatherstack/test_historical.py` | - Fetch specific date with hourly data |
| `/historical` (time-series) | Standard+ | `tests/weatherstack/test_historical.py` | - Fetch range using `historical_date_start` & `historical_date_end` |
| `/forecast` | Professional+ | `tests/weatherstack/test_forecast.py` | - Forecast one day with hourly breakdown |
| `/marine` | Standard+ | `tests/weatherstack/test_marine.py` | - Marine forecast for lat/lon with `tide=yes`, hourly |
| `/past-marine` | Standard+ | `tests/weatherstack/test_past_marine.py` | - Historical marine time series for lat/lon with tide |
| `/autocomplete` | Standard+ | `tests/weatherstack/test_autocomplete.py` | - Search for locations and validate lat/lon in results |

Notes:
- Some endpoints/features require paid plans. Such tests are marked with `@pytest.mark.paid_plan` and will be auto-skipped if the API returns a plan limitation error (`success=false` + `error` payload).
- Default locations and dates are defined in `config.py`. Adjust as needed.
- Rate limits apply; rapid repeated runs may trigger errors.

## Project structure
```
./
  ├─ tests/
  │   ├─ weatherstack/
  │   │   ├─ test_current.py
  │   │   ├─ test_historical.py
  │   │   ├─ test_forecast.py
  │   │   ├─ test_marine.py
  │   │   ├─ test_past_marine.py
  │   │   └─ test_autocomplete.py
  │   └─ ui/
  │       ├─ test_twitch_mobile.py
  │       └─ pages/
  │           ├─ home_page.py
  │           ├─ search_page.py
  │           └─ streamer_page.py
  ├─ utils/
  │   └─ api_client.py
  ├─ config.py
  ├─ conftest.py
  ├─ pytest.ini
  ├─ requirements.txt
  ├─ .env.template
  ├─ .env
  ├─ .gitignore
  └─ README.md
```
