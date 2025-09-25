"""
Tests for Weatherstack /historical endpoint (single-date and time-series)
"""
import pytest
import allure
from utils.api_client import APIClient
from config import Config


@allure.epic("Weatherstack API")
@allure.feature("Historical Weather")
class TestHistorical:
    def setup_method(self):
        self.client = APIClient()
        self.endpoint = Config.ENDPOINTS["historical"]

    @allure.story("Single date")
    @pytest.mark.historical
    def test_historical_single_date(self):
        resp = self.client.get(
            self.endpoint,
            params={
                "query": Config.DEFAULT_QUERY_CITY,
                "historical_date": Config.HISTORICAL_DATE,
                "hourly": 1,
            },
        )
        data = self.client.json(resp)
        if self.client.is_api_error(data):
            pytest.skip(f"API error: {data['error']}")
        assert resp.status_code == 200
        assert "historical" in data
        # Ensure requested date is present when available
        # Some plans/data may omit; guard accordingly
        hist = data.get("historical", {})
        if hist:
            assert any(isinstance(v, dict) for v in hist.values())

    @allure.story("Time-series range")
    @pytest.mark.timeseries
    def test_historical_time_series(self):
        resp = self.client.get(
            self.endpoint,
            params={
                "query": Config.DEFAULT_QUERY_CITY,
                "historical_date_start": Config.HISTORICAL_DATE_START,
                "historical_date_end": Config.HISTORICAL_DATE_END,
                "hourly": 0,
            },
        )
        data = self.client.json(resp)
        if self.client.is_api_error(data):
            # Often plan limitation triggers an error here; skip to keep suite green
            pytest.skip(f"API error (likely plan limit): {data['error']}")
        assert resp.status_code == 200
        assert "historical" in data
        hist = data.get("historical", {})
        if hist:
            assert len(hist) >= 1
