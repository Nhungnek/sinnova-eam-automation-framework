import time
import os
from selenium.common import ElementNotInteractableException
from selenium.webdriver import ActionChains, Keys
from selenium.webdriver.remote.webdriver import BaseWebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException, InvalidElementStateException, WebDriverException
from config import *
from pages.locators.equipment_location_locators import *
from pages.locators.inventory_locators import *
from pages.locators.liquidation_locators import *
from pages.locators.login_locators import *
from pages.locators.asset_card_locators import *


def safe_print(*args, **kwargs):
    try:
        print(*args, **kwargs)
    except UnicodeEncodeError:
        safe_args = [str(arg).encode('utf-8', errors='replace').decode('utf-8') for arg in args]
        print(*safe_args, **kwargs)


class BasePage(BaseWebDriver):
    def __init__(self, driver, timeout=30):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self.first_bar_code = None

    def open(self, url):
        self.driver.get(url)

    def find(self, by, value):
        return self.wait.until(EC.presence_of_element_located((by, value)))

    def click(self, by, value):
        try:
            element = self.wait.until(EC.element_to_be_clickable((by, value)))
            try:
                element.click()
            except (ElementClickInterceptedException, WebDriverException) as exc:
                safe_print(f"Standard click failed on element {value}, retrying with JS click: {exc}")
                self.driver.execute_script("arguments[0].click();", element)
        except TimeoutException:
            safe_print(f"Timeout waiting for clickable element: {value}")
            raise
        time.sleep(2)  # Đợi ngắn để hệ thống nhận diện click

    def type(self, by, value, text, clear_first=True):
        element = self.find(by, value)
        if clear_first:
            try:
                element.clear()
            except (InvalidElementStateException, WebDriverException) as exc:
                safe_print(f"Clear failed on element {value}, sending keys without clear: {exc}")
        try:
            element.send_keys(text)
        except (InvalidElementStateException, ElementNotInteractableException) as exc: # Thêm lỗi NotInteractable
            safe_print(f"Send keys failed on element {value}; trying JS value set with events: {exc}")
            try:
                # SỬA ĐỔI Ở ĐÂY: Thêm trigger các sự kiện change, input, blur
                script = """
                var el = arguments[0];
                var val = arguments[1];
                el.value = val;
                // Kích hoạt chuỗi sự kiện để hệ thống nhận diện thay đổi
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
                el.dispatchEvent(new Event('blur', { bubbles: true }));
                """
                self.driver.execute_script(script, element, text)
                safe_print(f"JS set value with events succeeded for {value}")
            except Exception as js_exc:
                safe_print(f"JS set value also failed for {value}: {js_exc}")
                raise
        time.sleep(2)  # Đợi ngắn để hệ thống nhận diện thay đổi

    def text(self, by, value):
        element = self.find(by, value)
        # Lấy 'value' nếu là input, nếu không thì lấy '.text'
        val = element.get_attribute("value")
        if val is not None and val.strip() != "":
            return val.strip()
        return element.text.strip()

    def exists(self, by, value):
        try:
            self.find(by, value)
            safe_print(f"Element found: {value}")
            return True
        except Exception:
            safe_print(f"Element not found: {value}")
            return False
        
    def save_debug_snapshot(self, name):
        debug_html = os.path.join(os.path.dirname(__file__), '..', '..', 'test', f'debug_{name}.html')
        debug_png = os.path.join(os.path.dirname(__file__), '..', '..', 'test', f'debug_{name}.png')
        with open(debug_html, 'w', encoding='utf-8') as f:
            f.write(self.driver.page_source)
        try:
            self.driver.save_screenshot(debug_png)
        except Exception:
            pass
        safe_print(f"Saved debug snapshot '{name}' to {debug_html} and {debug_png}")

    def switch_to_frame(self, frame_reference):
        self.driver.switch_to.frame(frame_reference)

    def switch_to_default_content(self):
        self.driver.switch_to.default_content()

class LoginPage(BasePage):
    def login(self, USERNAME, PASSWORD):
        self.type(By.XPATH, USERNAME_INPUT, text=USERNAME)
        self.type(By.XPATH, PASSWORD_INPUT, text=PASSWORD)
        self.click(By.XPATH, LOGIN_BUTTON)
        return self.exists(By.XPATH, EAM_MENU_LINK)
    
class AssetListPage(BasePage):
    def add_asset(self, asset_type = "Tài sản cố định hữu hình", asset_name="Máy tính xách tay A1", 
                  group_asset="LAPTOP", dvt="Chiếc", number="1", price="20000000", month_kh="36"):
        
        safe_print("Starting add_asset")
        safe_print("Current URL:", self.driver.current_url)
        safe_print("Driver:", self.driver)
        self.click(By.XPATH, ADD_BUTTON)
        safe_print("Clicked ADD_BUTTON")

        # Switch to the add asset
        iframe_element = self.find(By.XPATH, "//iframe[@class='k-content-frame']")
        safe_print("iframe_element:", iframe_element)
        self.switch_to_frame(iframe_element)

        # Input Ma_loai_tscd
        self.type(By.XPATH, INPUT_TYPE, text=asset_type)
        safe_print(f"Selected asset type: {asset_type}")

        # Input Ten_thietbi
        self.type(By.XPATH, TEN_COMBOBOX, text=asset_name)
        safe_print(f"Entered asset name: {asset_name}")

        # Input Ma_dvt and So_luong
        self.type(By.XPATH, DVT_COMBOBOX, text=dvt)
        safe_print(f"Selected unit of measure: {dvt}")
        element = self.find(By.XPATH, NUMBER_INPUT)
        self.type(By.XPATH, NUMBER_INPUT, text=number)
        safe_print(f"Entered quantity: {number}")

        # Input Ma_nhom_tscd
        self.type(By.XPATH, NHOM_COMBOBOX, text=group_asset)
        safe_print(f"Selected asset group: {group_asset}")
        bar_code = self.text(By.XPATH, BAR_CODE)
        safe_print(f"Generated barcode: {self.text(By.XPATH, BAR_CODE)}")
        safe_print(f"Generated barcode: {bar_code}")

        # Depreciation Tab
        self.click(By.XPATH, DEPRECTION_TAB)

        # Input Giatri_nte and Thang_kh
        self.type(By.XPATH, NGUYENGIA_COMBOBOX, text=price)
        safe_print(f"Entered price: {price}")
        self.type(By.XPATH, MONTH_KH, text=month_kh)
        safe_print(f"Entered depreciation months: {month_kh}")

        self.click(By.XPATH, SAVE_BUTTON)
        self.switch_to_default_content()
        time.sleep(2)
        self.first_bar_code = self.text(By.XPATH, FIRST_ASSET_BARCODE)
        safe_print(f"First asset barcode on list: {self.first_bar_code}")

        if bar_code == self.first_bar_code:
            safe_print(f"✅ Asset added successfully with barcode: {bar_code}")
            return bar_code
        else:
            safe_print(f"❌ Failed to add asset. Expected barcode: {bar_code}, but found: {self.text(By.XPATH, FIRST_ASSET_BARCODE)}")
            return None

class AssetDetailPage(BasePage):
    def locate_equipment(self,status="Cấp phát", employee="Nguyen Annie", description="Laptop", asset_name=""):

        safe_print("Starting locate_equipment")
        safe_print("Current URL:", self.driver.current_url)
        safe_print("Driver:", self.driver)
        self.click(By.XPATH, ADD_BUTTON)
        safe_print("Clicked ADD_BUTTON")

        # Switch to the add asset
        iframe_element = self.find(By.XPATH, "//iframe[@class='k-content-frame']")
        safe_print("iframe_element:", iframe_element)
        self.switch_to_frame(iframe_element)

        # Input description and employee
        self.type(By.XPATH, DIENGIAI_COMBOBOX, text=description)
        safe_print(f"Entered description: {description}")

        # Input employee information
        self.type(By.XPATH, NHANVIEN_INPUT, text=employee)
        self.click(By.XPATH, FIRST_EMPLOYEE)  # Click để chọn nhân viên sau khi nhập
        safe_print(f"Entered employee: {employee}")

        # Input combobox status information
        self.click(By.XPATH, TRANGTHAI_COMBOBOX)
        self.click(By.XPATH, LOCATE_FIRST_STATUS)
        safe_print(f"Selected status: {status}")
        
        # Get generated request ID
        request_id = self.text(By.XPATH, REQUEST_ID)
        safe_print(f"Generated request ID: {request_id}")

        # Asset Tab
        # Add asset to allocation
        self.click(By.XPATH, ALLOCATE_ADD_ASSET_BUTTON)

        # Input MA_THIET_BI
        self.type(By.XPATH, MA_THIET_BI, text=asset_name)
        self.click(By.XPATH, FIRST_ASSET)
        safe_print(f"Entered asset name: {asset_name}")

        # Save allocation
        self.click(By.XPATH, LOCATION_SAVE_BUTTON)
        self.switch_to_default_content()
        time.sleep(2)

        if request_id == self.text(By.XPATH, FIRST_REQUEST_ID):
            print(f"✅ Equipment allocated successfully with request ID: {request_id}")
            return request_id
        else:
            print(f"❌ Failed to allocate equipment. Expected request ID: {request_id}, but found: {self.text(By.XPATH, FIRST_REQUEST_ID)}")
            return None
        
class InventoryPage(BasePage):
    def inventory_asset(self, title = "Kiểm kê tài sản quý 2", company_name = "[A] Tập đoàn kinh tế Global"):
        safe_print("Starting inventory_asset")
        safe_print("Current URL:", self.driver.current_url)
        safe_print("Driver:", self.driver)
        self.click(By.XPATH, INVENTORY_ADD_BUTTON)
        safe_print("Create new inventory")

        # Switch to the inventory asset
        iframe_element = self.find(By.XPATH, "//iframe[@class='k-content-frame']")
        safe_print("iframe_element:", iframe_element)
        self.switch_to_frame(iframe_element)

        # Get generated inventory request ID
        inventory_request_id = self.text(By.XPATH, INVENTORY_REQUEST_ID)
        safe_print(f"Generated inventory request ID: {inventory_request_id}")

        # Input title and company name
        self.type(By.XPATH, TIEUDE_INPUT, text=title)
        safe_print(f"Entered title: {title}")
        self.type(By.XPATH, DONVI_COMBOBOX, text=company_name)
        self.click(By.XPATH, FIRST_COMPANY)  # Click để chọn công ty sau khi nhập
        safe_print(f"Selected company: {company_name}")

        # Save inventory
        self.click(By.XPATH, INVENTORY_SAVE_BUTTON)
        self.click(By.XPATH, CLOSE_ASSET_BUTTON)  # Đóng cửa sổ sau khi lưu
        self.switch_to_default_content()
        time.sleep(2)

        # Verify inventory creation
        if inventory_request_id in self.text(By.XPATH, FIRST_INVENTORY_REQUEST_ID):
            safe_print(f"✅ Inventory created successfully with request ID: {inventory_request_id}")
            return inventory_request_id
        else:
            safe_print(f"❌ Failed to create inventory. Expected request ID: {inventory_request_id}, but found: {self.text(By.XPATH, FIRST_INVENTORY_REQUEST_ID)}")
            return None


class LiquidationPage(BasePage):
    def liquidation_asset(self, council="Tập đoàn kinh tế Global", reason="Nhượng bán tài sản", current_status="Đang sử dụng"):
        safe_print("Starting liquidation_asset")
        safe_print("Current URL:", self.driver.current_url)
        safe_print("Driver:", self.driver)
        self.click(By.XPATH, LIQUIDATION_ADD_BUTTON)
        safe_print("Create new liquidation")

        # Switch to the inventory asset
        iframe_element = self.find(By.XPATH, "//iframe[@class='k-content-frame']")
        safe_print("iframe_element:", iframe_element)
        self.switch_to_frame(iframe_element)

        # Get generated liquidation request ID
        liquidation_request_id = self.text(By.XPATH, LIQUIDATION_REQUEST_ID)
        safe_print(f"Generated liquidation request ID: {liquidation_request_id}")    

        # Input council, reason and current status
        self.type(By.XPATH, HOIDONG_INPUT, text=council)
        safe_print(f"Entered council: {council}")

        self.type(By.XPATH, LYDO_COMBOBOX, text=reason)
        self.click(By.XPATH, FIRST_REASON)  # Click để chọn lý do sau khi nhập
        safe_print(f"Entered reason: {reason}")

        self.type(By.XPATH, HIENTRANG_COMBOBOX, text=current_status)
        self.click(By.XPATH, LIQUIDATION_FIRST_STATUS)  # Click để chọn tình trạng sau khi nhập
        safe_print(f"Entered current status: {current_status}")

        # Save liquidation
        self.click(By.XPATH, LIQUIDATION_SAVE_BUTTON)
        self.switch_to_default_content()
        time.sleep(2)

        # Verify liquidation creation
        if liquidation_request_id == self.text(By.XPATH, FIRST_LIQUIDATION_REQUESTED_ID):
            safe_print(f"✅ Liquidation created successfully with request ID: {liquidation_request_id}")
            return liquidation_request_id
        else:
            safe_print(f"❌ Failed to create liquidation. Expected request ID: {liquidation_request_id}, but found: {self.text(By.XPATH, FIRST_LIQUIDATION_REQUESTED_ID)}")
            return None

        
        

