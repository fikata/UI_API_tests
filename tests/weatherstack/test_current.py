"""
Tests for Weatherstack /current endpoint
"""
import pytest
import allure
from utils.api_client import APIClient
from config import Config


@allure.epic("Weatherstack API")
@allure.feature("Current Weather")
@pytest.mark.current
class TestCurrent:
    def setup_method(self):
        self.client = APIClient()
        self.endpoint = Config.ENDPOINTS["current"]

    @allure.story("Happy path")
    def test_current_by_city(self):
        resp = self.client.get(self.endpoint, params={"query": Config.DEFAULT_QUERY_CITY})
        data = self.client.json(resp)
        if self.client.is_api_error(data):
            pytest.skip(f"API error: {data['error']}")
        assert resp.status_code == 200
        assert "location" in data and "current" in data
        assert data["request"]["type"] in {"City", "LatLon", "IP", "Zipcode"}

    @allure.story("Units option")
    @pytest.mark.parametrize("units", ["m", "s", "f"])
    def test_current_with_units(self, units):
        resp = self.client.get(self.endpoint, params={"query": Config.DEFAULT_QUERY_CITY, "units": units})
        data = self.client.json(resp)
        if self.client.is_api_error(data):
            pytest.skip(f"API error: {data['error']}")
        assert resp.status_code == 200
        assert "current" in data

    @allure.story("Invalid query")
    def test_current_invalid_query(self):
        resp = self.client.get(self.endpoint, params={"query": ""})
        data = self.client.json(resp)
        # Expect either API error or a 200 with error payload depending on service behavior
        if self.client.is_api_error(data):
            assert data["success"] is False
            assert "error" in data
        else:
            assert resp.status_code in (200, 400, 422)
