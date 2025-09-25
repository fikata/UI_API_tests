"""
Tests for Weatherstack /autocomplete endpoint
"""
import pytest
import allure
from utils.api_client import APIClient
from config import Config


@allure.epic("Weatherstack API")
@allure.feature("Autocomplete")
@pytest.mark.autocomplete
class TestAutocomplete:
    def setup_method(self):
        self.client = APIClient()
        self.endpoint = Config.ENDPOINTS["autocomplete"]

    @allure.story("Basic search")
    def test_autocomplete_by_name(self):
        resp = self.client.get(self.endpoint, params={"query": "london"})
        data = self.client.json(resp)
        if self.client.is_api_error(data):
            pytest.skip(f"API error: {data['error']}")
        assert resp.status_code == 200
        assert "results" in data
        results = data.get("results", [])
        if results:
            first = results[0]
            assert "name" in first
            assert "lat" in first and "lon" in first
