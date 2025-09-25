"""
Page Object: Twitch Mobile Home Page (https://m.twitch.tv)
"""
from __future__ import annotations
from typing import Optional
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class HomePage:
    URL = "https://m.twitch.tv"

    # Locators (with fallbacks for resilience on UI changes)
    SEARCH_ICON = (
        (By.CSS_SELECTOR, "button[aria-label='Search']"),
        (By.CSS_SELECTOR, "button[aria-label*='earch']"),
        (By.CSS_SELECTOR, "a[href='/search']"),
        (By.XPATH, "//a[contains(@href,'/search')]"),
        (By.CSS_SELECTOR, "button[data-a-target='search-box-toggle']"),
        (By.XPATH, "//button[contains(@aria-label,'earch') or contains(@data-a-target,'search') or contains(@data-test-selector,'search')]")
    )
    COOKIE_ACCEPT = (
        (By.XPATH, "//button[contains(., 'Accept') or contains(., 'I Accept')]") ,
        (By.CSS_SELECTOR, "button#accept-all-cookies"),
        (By.XPATH, "//button[contains(.,'Accept All')]"),
    )

    def __init__(self, driver: WebDriver):
        self.driver = driver

    @allure.step("Open Twitch mobile home page")
    def open(self) -> "HomePage":
        self.driver.get(self.URL)
        return self

    @allure.step("Accept cookies if prompt appears")
    def accept_cookies_if_present(self) -> "HomePage":
        for by, value in self.COOKIE_ACCEPT:
            try:
                el = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((by, value))
                )
                # Scroll and try JS click to avoid intercept
                try:
                    self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                except Exception:
                    pass
                try:
                    self.driver.execute_script("arguments[0].click();", el)
                except Exception:
                    try:
                        el.click()
                    except Exception:
                        # Try ESC to dismiss overlays then JS click again
                        try:
                            from selenium.webdriver.common.keys import Keys
                            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                            self.driver.execute_script("arguments[0].click();", el)
                        except Exception:
                            continue
                break
            except Exception:
                continue
        return self

    @allure.step("Click Search icon")
    def click_search(self) -> None:
        # Try to wait for and click a search control
        for by, value in self.SEARCH_ICON:
            try:
                el = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((by, value))
                )
                el.click()
                return
            except Exception:
                continue
        # Fallback: navigate directly to /search if icon not found
        with allure.step("Fallback: navigate directly to /search"):
            self.driver.get(self.URL + "/search")
