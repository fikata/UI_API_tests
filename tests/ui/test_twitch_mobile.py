"""
UI test: Twitch mobile site flow using Chrome mobile emulation
Steps:
1) Go to https://m.twitch.tv
2) Click on Search icon
3) Enter the input -> "Starcraft II"
4) Scroll down 2 times
5) Select a streamer
6) Open the page of the streamer
7) Close any pop-up and modal windows if they showed in this page
8) Wait until the page is loaded completely
9) Take a screenshot
"""
import pytest
import allure
from .pages.home_page import HomePage
from .pages.search_page import SearchPage
from .pages.streamer_page import StreamerPage


@pytest.mark.ui
@allure.epic("Twitch Mobile")
@allure.feature("Search and open streamer")
class TestTwitchMobile:
    @allure.story("Search for Starcraft II and open a streamer page")
    def test_twitch_mobile_search_flow(self, driver):
        query = "Starcraft II"

        # 1) Open home page
        home = HomePage(driver).open().accept_cookies_if_present()

        # 2) Click search icon
        home.click_search()

        # 3) Enter the input -> query
        search = SearchPage(driver).type_query(query)

        # 4) Scroll down 2 times
        search.scroll_results(times=2)

        # 5) Select a streamer
        search.select_first_streamer()

        # 6) Open the page of the streamer -> already navigated by click
        streamer = StreamerPage(driver)

        # 7) Close popups/modals
        streamer.close_popups_if_any()

        # 8) Wait until page loaded completely
        streamer.wait_loaded()

        # 9) Take a screenshot and attach to Allure
        screenshot_path = streamer.take_screenshot("twitch_streamer.png")
        assert screenshot_path
