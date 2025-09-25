"""
Pytest configuration and shared fixtures for Weatherstack tests
"""
import os
import pytest
import allure
from config import Config
from utils.api_client import APIClient
from typing import Optional, Generator

# Try to import Selenium bits for UI tests; keep API-only runs working if not installed
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.common.by import By
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except Exception:  # pragma: no cover
    SELENIUM_AVAILABLE = False


@pytest.fixture(scope="session")
def api_client() -> APIClient:
    # Only enforce API key presence when API client is actually used
    if not Config.ACCESS_KEY or Config.ACCESS_KEY == "your-weatherstack-key-here":
        pytest.skip("WEATHERSTACK_KEY is not set in environment or .env file. Set it before running API tests.")
    return APIClient()


@pytest.fixture(scope="session", autouse=True)
def ensure_api_key():
    # Do not force-skip entire session; UI tests should run regardless.
    # API tests will validate key via api_client fixture.
    return


@pytest.fixture(autouse=True)
def allure_context(request):
    allure.dynamic.feature("Weatherstack API")
    allure.dynamic.title(request.node.name)
    yield


def _write_allure_environment(config: pytest.Config) -> None:
    """Write Allure environment.properties file to the results directory.
    Avoids using allure.environment (not present in allure-pytest API).
    """
    # Determine allure results directory
    alluredir = config.getoption("--alluredir") or os.environ.get("ALLURE_RESULTS_DIR", "allure-results")
    try:
        os.makedirs(alluredir, exist_ok=True)
        env_path = os.path.join(alluredir, "environment.properties")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write(f"API_BASE_URL={Config.BASE_URL}\n")
            f.write(f"DEFAULT_CITY={Config.DEFAULT_QUERY_CITY}\n")
            f.write(f"HISTORICAL_DATE={Config.HISTORICAL_DATE}\n")
    except Exception:
        # Non-fatal: tests can still run without environment metadata
        pass


def pytest_configure(config):
    # Allure env metadata written to file
    _write_allure_environment(config)
    # Custom markers
    for m in [
        "current",
        "historical",
        "timeseries",
        "forecast",
        "marine",
        "past_marine",
        "autocomplete",
        "paid_plan",  # endpoints that require paid plans
        "ui",         # Selenium UI tests
    ]:
        config.addinivalue_line("markers", f"{m}: mark tests for {m} endpoint")


# =============================
# Selenium / UI fixtures
# =============================

def _get_mobile_chrome_options(device_name: str = "iPhone X", headless: bool = True) -> "ChromeOptions":
    options = ChromeOptions()
    mobile_emulation = {"deviceName": device_name}
    options.add_experimental_option("mobileEmulation", mobile_emulation)
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=390,844")  # Typical iPhone 12 Pro size
    return options


@pytest.fixture(scope="session")
def chrome_binary_path() -> Optional[str]:
    """Optional: set CHROME_BIN to override Chrome binary path."""
    return os.environ.get("CHROME_BIN")


@pytest.fixture(scope="session")
def chrome_device_name() -> str:
    return os.environ.get("MOBILE_DEVICE_NAME", "iPhone X")


@pytest.fixture(scope="session")
def chrome_headless() -> bool:
    return os.environ.get("HEADLESS", "true").lower() in {"1", "true", "yes"}


@pytest.fixture(scope="session")
def mobile_chrome_options(chrome_device_name: str, chrome_headless: bool, chrome_binary_path: Optional[str]):
    if not SELENIUM_AVAILABLE:
        pytest.skip("Selenium not available. Install selenium and webdriver-manager to run UI tests.")
    options = _get_mobile_chrome_options(device_name=chrome_device_name, headless=chrome_headless)
    if chrome_binary_path:
        options.binary_location = chrome_binary_path
    return options


@pytest.fixture(scope="function")
def driver(mobile_chrome_options) -> Generator:
    if not SELENIUM_AVAILABLE:
        pytest.skip("Selenium not available. Install selenium and webdriver-manager to run UI tests.")
    service = ChromeService(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=mobile_chrome_options)
    driver.set_page_load_timeout(60)
    driver.implicitly_wait(5)
    yield driver
    try:
        driver.quit()
    except Exception:
        pass
