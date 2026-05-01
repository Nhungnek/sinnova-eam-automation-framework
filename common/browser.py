from time import sleep
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from pages.utils.base_page import *

def create_chrome_driver(chrome_driver_path=None, headless=False):
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    if headless:
        options.add_argument("--headless=new")

    if chrome_driver_path:
        service = Service(chrome_driver_path)
        return webdriver.Chrome(service=service, options=options)
    return webdriver.Chrome(options=options)


def create_driver(browser="chrome", chrome_driver_path=None, headless=False):
    manager = BrowserManager(browser=browser, driver_path=chrome_driver_path, headless=headless)
    return manager.open()

def login_and_get_driver(login_url, username, password, browser="chrome", chrome_driver_path=None, headless=False):
    manager = BrowserManager(browser=browser, driver_path=chrome_driver_path, headless=headless)
    return manager.open_and_login(login_url, username, password)

def add_asset_and_get_barcode(add_asset_url, asset_information, browser="chrome", chrome_driver_path=None, headless=False):
    manager = BrowserManager(browser=browser, driver_path=chrome_driver_path, headless=headless)
    return manager.add_asset(add_asset_url, asset_information)

class BrowserManager:
    def __init__(self, browser="chrome", driver_path=None, headless=False, max_retries=3, retry_delay=1):
        self.browser = browser.lower()
        self.driver_path = driver_path
        self.headless = headless
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.driver = None

    def _create_chrome_driver(self):
        options = Options()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        if self.headless:
            options.add_argument("--headless=new")

        if self.driver_path:
            service = Service(self.driver_path)
            return webdriver.Chrome(service=service, options=options)
        return webdriver.Chrome(options=options)

    def _create_driver(self):
        if self.browser == "chrome":
            return self._create_chrome_driver()
        raise ValueError(f"Unsupported browser: {self.browser}")

    def open(self):
        if self.is_open:
            return self.driver

        last_exception = None
        for attempt in range(1, self.max_retries + 1):
            try:
                self.driver = self._create_driver()
                return self.driver
            except WebDriverException as exc:
                last_exception = exc
                sleep(self.retry_delay)

        raise last_exception or RuntimeError("Unable to open browser")

    def close(self):
        if self.driver:
            try:
                self.driver.quit()
            finally:
                self.driver = None

    def open_and_login(self, login_url, username, password):
        driver = self.open()
        driver.set_page_load_timeout(30)
        driver.set_script_timeout(30)
        driver.get(login_url)
        LoginPage(driver).login(username, password)
        return driver
    
    def add_asset(self, add_asset_url, asset_information):
        driver = self.open()
        driver.set_page_load_timeout(30)
        driver.set_script_timeout(30)
        driver.get(add_asset_url)
        asset_list_page = AssetListPage(driver)
        return asset_list_page.add_asset(**asset_information)

    @property
    def is_open(self):
        try:
            return self.driver is not None and self.driver.session_id is not None
        except Exception:
            return False
