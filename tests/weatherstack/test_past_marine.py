"""
Tests for Weatherstack /past-marine endpoint
"""
import pytest
import allure
from utils.api_client import APIClient
from config import Config


@allure.epic("Weatherstack API")
@allure.feature("Historical Marine")
@pytest.mark.past_marine
@pytest.mark.paid_plan
class TestPastMarine:
    def setup_method(self):
        self.client = APIClient()
        self.endpoint = Config.ENDPOINTS["past_marine"]

    @allure.story("Historical range")
    def test_past_marine_time_series(self):
        resp = self.client.get(
            self.endpoint,
            params={
                "latitude": Config.DEFAULT_LAT,
                "longitude": Config.DEFAULT_LON,
                "historical_date_start": Config.HISTORICAL_DATE_START,
                "historical_date_end": Config.HISTORICAL_DATE_END,
                "hourly": 1,
                "tide": "yes",
            },
        )
        data = self.client.json(resp)
        if self.client.is_api_error(data):
            pytest.skip(f"API error (likely plan limit): {data['error']}")
        assert resp.status_code == 200
        assert any(k in data for k in ("historical", "forecast"))
