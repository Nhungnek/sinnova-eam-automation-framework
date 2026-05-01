import os
import sys
import time
from selenium.common.exceptions import WebDriverException, TimeoutException

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from common.browser import *
from common.test_reporter import TestReporter
from pages.locators.login_locators import *
from pages.locators.equipment_location_locators import *
from pages.locators.asset_card_locators import *
from config import *

class TestEAM(object):
    def setup_method(self, method):
        print(f"\nSetting up for test: {method.__name__}")
        self.driver = login_and_get_driver(
            login_url=EAM_LINK,
            username=USERNAME,
            password=PASSWORD,
            browser="chrome",
            chrome_driver_path=None,
            headless=False)
        self.bar_code = None

    def teardown_method(self, method):
        print(f"Tearing down after test: {method.__name__}")
        if hasattr(self, 'driver') and self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                print(f"Error closing driver: {e}")
    
    def test_add_asset(self):
        asset_information = {
            "asset_type": "Tài sản cố định hữu hình",
            "asset_name": "Máy tính xách tay A1",
            "group_asset": "LAPTOP",
            "dvt": "Chiếc",
            "number": "1",
            "price": "20000000",
            "month_kh": "36"
        }
        asset_list_page = AssetListPage(self.driver)
        asset_list_page.open(ASSETS_CARD_LINK)
        bar_code = asset_list_page.add_asset(**asset_information)
        assert bar_code, "Failed to add asset"

    def test_allocate_equipment(self):
        locate_equipment_infor = {
            "status": "Cấp phát",
            "employee": "Tran Tommy",
            "description": "Laptop",
            "asset_name": "Máy tính xách tay A1"
        }
        asset_detail_page = AssetDetailPage(self.driver)
        asset_detail_page.open(EQUIPMENT_ALLOCATION_LINK)
        requested_id = asset_detail_page.locate_equipment(**locate_equipment_infor)
        assert requested_id, "Failed to allocate equipment"

    def test_inventory(self):
        inventory_infor = {
            "title": "Kiểm kê tài sản quý 2",
            "company_name": "Tập đoàn kinh tế Global"
        }
        inventory_page = InventoryPage(self.driver)
        inventory_page.open(INVENTORY_LINK)
        inventory_request_id = inventory_page.inventory_asset(**inventory_infor)
        assert inventory_request_id, "Failed to create inventory"

    def test_liquidation(self):
        liquidation_infor = {
            "council": "Tập đoàn kinh tế Global",
            "reason": "Nhượng bán tài sản",
            "current_status": "Đang sử dụng",
        }
        liquidation_page = LiquidationPage(self.driver)
        liquidation_page.open(LIQUIDATION_LINK)
        liquidation_request_id = liquidation_page.liquidation_asset(**liquidation_infor)
        assert liquidation_request_id, "Failed to create liquidation request"
 