"""
Tests for Weatherstack /forecast endpoint
"""
import pytest
import allure
from utils.api_client import APIClient
from config import Config


@allure.epic("Weatherstack API")
@allure.feature("Forecast")
@pytest.mark.forecast
@pytest.mark.paid_plan
class TestForecast:
    def setup_method(self):
        self.client = APIClient()
        self.endpoint = Config.ENDPOINTS["forecast"]

    @allure.story("Forecast days")
    def test_forecast_one_day_hourly(self):
        resp = self.client.get(
            self.endpoint,
            params={
                "query": Config.DEFAULT_QUERY_CITY,
                "forecast_days": 1,
                "hourly": 1,
            },
        )
        data = self.client.json(resp)
        if self.client.is_api_error(data):
            pytest.skip(f"API error (likely plan limit): {data['error']}")
        assert resp.status_code == 200
        assert "forecast" in data
        # validate first date key exists
        forecast = data.get("forecast", {})
        if forecast:
            first_date, first_val = next(iter(forecast.items()))
            assert isinstance(first_val, dict)
