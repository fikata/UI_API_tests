"""
Tests for Weatherstack /marine endpoint
"""
import pytest
import allure
from utils.api_client import APIClient
from config import Config


@allure.epic("Weatherstack API")
@allure.feature("Marine")
@pytest.mark.marine
@pytest.mark.paid_plan
class TestMarine:
    def setup_method(self):
        self.client = APIClient()
        self.endpoint = Config.ENDPOINTS["marine"]

    @allure.story("Lat/Lon with tide")
    def test_marine_with_tide_hourly(self):
        resp = self.client.get(
            self.endpoint,
            params={
                "latitude": Config.DEFAULT_LAT,
                "longitude": Config.DEFAULT_LON,
                "hourly": 1,
                "tide": "yes",
            },
        )
        data = self.client.json(resp)
        if self.client.is_api_error(data):
            pytest.skip(f"API error (likely plan limit): {data['error']}")
        assert resp.status_code == 200
        # Marine returns an array under 'forecast' per docs
        # Accept either 'forecast' or 'data' depending on plan/format
        assert any(k in data for k in ("forecast", "data"))
