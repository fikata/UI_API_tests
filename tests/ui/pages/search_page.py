"""
Page Object: Twitch Mobile Search Overlay/Page
"""
from __future__ import annotations
from typing import Optional
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException, ElementClickInterceptedException


class SearchPage:
    # Locators for search input
    SEARCH_INPUTS = (
        (By.CSS_SELECTOR, "input[type='search']"),
        (By.CSS_SELECTOR, "input[aria-label='Search']"),
        (By.XPATH, "//input[contains(@placeholder,'Search') or @type='search']"),
    )

    # A result card for streamers/channels
    STREAMER_RESULT = (
        (By.CSS_SELECTOR, "a[href*='/'] div:has(img)"),  # generic card containing image
        (By.XPATH, "//a[contains(@href,'/')][descendant::img]"),
        (By.CSS_SELECTOR, "a[data-a-target='search-result']"),
    )

    def __init__(self, driver: WebDriver):
        self.driver = driver

    @allure.step("Type search query: {query}")
    def type_query(self, query: str) -> "SearchPage":
        last_exc: Optional[Exception] = None
        for by, value in self.SEARCH_INPUTS:
            try:
                el = WebDriverWait(self.driver, 10).until(
                    EC.visibility_of_element_located((by, value))
                )
                el.clear()
                el.send_keys(query)
                el.send_keys(Keys.ENTER)
                return self
            except Exception as e:
                last_exc = e
                continue
        if last_exc:
            raise last_exc
        return self

    @allure.step("Scroll results {times} times")
    def scroll_results(self, times: int = 2) -> "SearchPage":
        # Ensure results have started loading
        try:
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located(self.STREAMER_RESULT[0])
            )
        except Exception:
            pass
        for _ in range(times):
            self.driver.execute_script("window.scrollBy(0, Math.max(200, window.innerHeight/2));")
        return self

    @allure.step("Select first streamer result")
    def select_first_streamer(self) -> None:
        # Wait for any result list to appear
        first_locator = self.STREAMER_RESULT[0]
        WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located(first_locator)
        )

        # Gather candidates by iterating locator strategies
        candidates = []
        for by, value in self.STREAMER_RESULT:
            try:
                candidates = self.driver.find_elements(by, value)
                if candidates:
                    break
            except Exception:
                continue

        if not candidates:
            raise TimeoutException("No streamer results found")

        target = candidates[0]
        # Scroll into view and attempt click
        try:
            self.driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth', block:'center'});", target)
        except Exception:
            pass

        try:
            WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable(target)).click()
            return
        except (ElementClickInterceptedException, TimeoutException):
            # JS click fallback to avoid overlays/intercepts
            try:
                self.driver.execute_script("arguments[0].click();", target)
                return
            except Exception as e:
                # Attempt clicking a slightly different target within the card
                for el in candidates:
                    try:
                        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                        el.click()
                        return
                    except Exception:
                        continue
                raise e
