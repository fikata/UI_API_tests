"""
Page Object: Twitch Mobile Streamer Page
"""
from __future__ import annotations
from typing import Optional
import time
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class StreamerPage:
    # Possible popups / modals close buttons
    POPUP_CLOSE_CANDIDATES = (
        (By.CSS_SELECTOR, "button[aria-label='Close']"),
        (By.XPATH, "//button[contains(@aria-label,'Close') or contains(.,'Close') or contains(.,'Got it')]"),
        (By.CSS_SELECTOR, "button[data-a-target='consent-banner-accept']"),
        (By.CSS_SELECTOR, "button[data-a-target='modal-close-button']"),
        (By.XPATH, "//button[contains(.,'Accept') or contains(.,'OK') or contains(.,'Dismiss')]")
    )

    # A page-is-loaded anchor (header/title or video player container)
    LOADED_ANCHORS = (
        (By.CSS_SELECTOR, "h1, h2, [data-a-target='stream-title']"),
        (By.CSS_SELECTOR, "video, div[data-a-target='player-overlay-click-handler']"),
        (By.XPATH, "//h1 | //h2 | //video")
    )

    def __init__(self, driver: WebDriver):
        self.driver = driver

    @allure.step("Close any visible popups or modals if present")
    def close_popups_if_any(self) -> "StreamerPage":
        for by, value in self.POPUP_CLOSE_CANDIDATES:
            try:
                elems = self.driver.find_elements(by, value)
                for el in elems:
                    try:
                        if el.is_displayed() and el.is_enabled():
                            el.click()
                            time.sleep(0.2)
                    except Exception:
                        continue
            except Exception:
                continue
        return self

    @allure.step("Wait until streamer page loaded completely")
    def wait_loaded(self, timeout: int = 20) -> "StreamerPage":
        last_exc: Optional[Exception] = None
        for by, value in self.LOADED_ANCHORS:
            try:
                WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((by, value))
                )
                return self
            except Exception as e:
                last_exc = e
                continue
        if last_exc:
            raise last_exc
        return self

    @allure.step("Take screenshot: {filename}")
    def take_screenshot(self, filename: str = "twitch_streamer.png") -> str:
        self.driver.save_screenshot(filename)
        try:
            with open(filename, "rb") as f:
                allure.attach(f.read(), name=filename, attachment_type=allure.attachment_type.PNG)
        except Exception:
            pass
        return filename
