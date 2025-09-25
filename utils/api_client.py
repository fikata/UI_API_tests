"""
Reusable HTTP client for Weatherstack API with Allure logging
"""
from typing import Dict, Any, Optional
import time
import requests
import allure
from config import Config


class APIClient:
    def __init__(self):
        self.base_url = Config.BASE_URL
        self.timeout = Config.TIMEOUT
        self.max_retries = Config.MAX_RETRIES
        self.default_params = {
            "access_key": Config.ACCESS_KEY
        }

    @allure.step("GET {endpoint}")
    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        merged = dict(self.default_params)
        if params:
            merged.update(params)

        last_exc: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            try:
                with allure.step(f"Attempt {attempt}: GET {url}"):
                    resp = requests.get(url, params=merged, timeout=self.timeout)
                    allure.attach(resp.request.url, name="Request URL", attachment_type=allure.attachment_type.TEXT)
                    allure.attach(str(resp.status_code), name="Status Code", attachment_type=allure.attachment_type.TEXT)
                    try:
                        allure.attach(resp.text, name="Response Body", attachment_type=allure.attachment_type.JSON)
                    except Exception:
                        allure.attach(resp.text, name="Response Body (text)", attachment_type=allure.attachment_type.TEXT)
                    return resp
            except requests.RequestException as e:
                last_exc = e
                if attempt < self.max_retries:
                    time.sleep(2 ** (attempt - 1))
        if last_exc:
            raise last_exc
        raise RuntimeError("Request failed without exception")

    @staticmethod
    def json(resp: requests.Response) -> Dict[str, Any]:
        try:
            return resp.json()
        except ValueError:
            return {}

    @staticmethod
    def is_api_error(data: Dict[str, Any]) -> bool:
        return isinstance(data, dict) and data.get("success") is False and "error" in data

    @staticmethod
    def get_response_time_seconds(resp: requests.Response) -> float:
        return resp.elapsed.total_seconds() if resp.elapsed else 0.0
