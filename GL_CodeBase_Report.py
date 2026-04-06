import os
import time
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
from cryptography.fernet import Fernet
from selenium.webdriver.common.keys import Keys

# ==========================
# PATH SETUP
# ==========================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

# ==========================
# LOAD .ENV (ENCRYPTED)
# ==========================
ENV_PATH = os.path.join(CURRENT_DIR, ".env")
load_dotenv(dotenv_path=ENV_PATH, override=True)

SECRET_KEY = "Hui4R7NcnRyZE82EPGn2_AbquK8FqWN-qZrYR4bmEuk="
ENCRYPTED_USERNAME = os.getenv("ENC_USERNAME")
ENCRYPTED_PASSWORD = os.getenv("ENC_PASSWORD")

if not all([SECRET_KEY, ENCRYPTED_USERNAME, ENCRYPTED_PASSWORD]):
    raise Exception("❌ Missing encrypted credentials in .env file")

# ==========================
# DECRYPT CREDENTIALS
# ==========================
try:
    fernet = Fernet(SECRET_KEY.encode())
    USERNAME = fernet.decrypt(ENCRYPTED_USERNAME.encode()).decode()
    PASSWORD = fernet.decrypt(ENCRYPTED_PASSWORD.encode()).decode()
    print("✓ Credentials decrypted successfully")
except Exception as e:
    raise Exception(f"❌ Credential decryption failed: {e}")

# ==========================
# HELPER
# ==========================
def wait_for_loader(driver, timeout=30):
    try:
        WebDriverWait(driver, timeout).until(
            EC.invisibility_of_element_located((By.ID, "jqueryLoaderDiv"))
        )
        time.sleep(0.5)
    except:
        pass

# ==========================
# LOGIN
# ==========================
def erp_login():
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--disable-popup-blocking")

    print("Starting Chrome...")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=chrome_options
    )
    wait = WebDriverWait(driver, 30)

    try:
        print("Opening ERP login page...")
        driver.get("https://erp.assetline.lk/")
        wait_for_loader(driver)

        print("Entering credentials...")
        wait.until(EC.presence_of_element_located((By.ID, "strUserName"))).send_keys(USERNAME)
        wait.until(EC.presence_of_element_located((By.ID, "strPassword"))).send_keys(PASSWORD)

        print("Clicking sign in...")
        wait.until(EC.element_to_be_clickable((By.ID, "idSignIn"))).click()
        wait_for_loader(driver)

        print("Clicking select button...")
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn.blue.btn-circle"))).click()
        wait_for_loader(driver)

        print("✓ Login successful!")
        return driver, wait

    except Exception as e:
        driver.save_screenshot("login_error.png")
        driver.quit()
        raise Exception(f"❌ ERP login failed: {e}")

# ==========================
# NAVIGATE TO FINANCE PAGE
# ==========================
def click_finance(driver, wait):
    print("Navigating to Finance page...")
    driver.get("https://erp.assetline.lk/Application/Home/FINANCE")
    wait_for_loader(driver)
    time.sleep(3)
    print("✓ Finance page loaded:", driver.current_url)

# ==========================
# CLICK GL ACCOUNT VIEW
# ==========================
def click_gl_account_view(driver, wait):
    print("Opening GL Account View...")

    # DEBUG: Find all elements containing 'GL Account View'
    all_elements = driver.find_elements(
        By.XPATH,
        "//*[contains(text(),'GL Account View') or contains(@innerHTML,'GL Account View')]"
    )
    print(f"Elements containing 'GL Account View': {len(all_elements)}")
    for i, el in enumerate(all_elements):
        print(f"  [{i}] tag={el.tag_name} | class='{el.get_attribute('class')}' | displayed={el.is_displayed()} | text='{el.text}'")

    # Try clicking each match via JS
    for el in all_elements:
        try:
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            time.sleep(0.5)
            driver.execute_script("arguments[0].click();", el)
            wait_for_loader(driver)
            time.sleep(2)
            print("✓ Clicked GL Account View element")
            print("URL after click:", driver.current_url)
            print("Page title after click:", driver.title)
            return
        except Exception as e:
            print(f"  Click failed on [{el.tag_name}]: {e}")

    print("❌ Could not find or click GL Account View")

# ==========================
# CLICK INQUIRY BUTTON
# ==========================
def click_inquiry(driver, wait):
    print("Clicking Inquiry button...")

    time.sleep(2)

    try:
        inquiry_btn = wait.until(
            EC.presence_of_element_located((By.ID, "btn_02366_Inquiry"))
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", inquiry_btn)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", inquiry_btn)
        wait_for_loader(driver)
        print("✓ Inquiry button clicked successfully")

    except Exception as e:
        print(f"❌ Inquiry button not found: {e}")

# ==========================
# ENTER GL CODE
# ==========================
def enter_gl_code(driver, wait, gl_code="1846"):
    print(f"Entering GL code: {gl_code}...")

    try:
        gl_input = wait.until(
            EC.presence_of_element_located((By.ID, "strSubLedgerCode_FINGLAccountView"))
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", gl_input)
        time.sleep(0.5)

        # Clear and enter GL code
        gl_input.clear()
        gl_input.send_keys(gl_code)

        # Trigger change events so ERP registers the value
        driver.execute_script("arguments[0].dispatchEvent(new Event('change', {bubbles:true}));", gl_input)
        driver.execute_script("arguments[0].dispatchEvent(new Event('input', {bubbles:true}));", gl_input)

        wait_for_loader(driver)
        print(f"✓ GL code entered: {gl_code}")

    except Exception as e:
        print(f"❌ GL code entry failed: {e}")


# ==========================
# ENTER DATE RANGE
# ==========================
def enter_date_range(driver, wait, from_date, to_date):
    print(f"Entering date range: {from_date} to {to_date}...")

    time.sleep(2)

    try:
        date_inputs = driver.find_elements(
            By.XPATH,
            "//span[contains(@class,'glyphicon-calendar')]/ancestor::div[contains(@class,'input-group')]//input"
        )

        print(f"Found {len(date_inputs)} date input fields")

        if len(date_inputs) >= 2:

            for idx, (inp, val) in enumerate([(date_inputs[0], from_date), (date_inputs[1], to_date)]):
                label = "From" if idx == 0 else "To"

                # Remove readonly, clear existing value
                driver.execute_script("arguments[0].removeAttribute('readonly');", inp)
                driver.execute_script("arguments[0].scrollIntoView({block:'center'});", inp)
                time.sleep(0.3)

                # Triple-click to select all then type
                inp.click()
                time.sleep(0.3)
                inp.send_keys(Keys.CONTROL + "a")
                time.sleep(0.2)
                inp.send_keys(Keys.DELETE)
                time.sleep(0.2)

                # Set value via JS first
                driver.execute_script(f"arguments[0].value = '{val}';", inp)

                # Then send_keys to simulate real typing
                inp.send_keys(val)

                # Fire all necessary events
                driver.execute_script("""
                    arguments[0].dispatchEvent(new Event('input',  {bubbles:true}));
                    arguments[0].dispatchEvent(new Event('change', {bubbles:true}));
                    arguments[0].dispatchEvent(new Event('blur',   {bubbles:true}));
                """, inp)

                time.sleep(0.5)
                actual = inp.get_attribute('value')
                print(f"✓ {label} date entered: {val} | Field shows: {actual}")

        else:
            print(f"❌ Expected 2 date fields but found {len(date_inputs)}")

        wait_for_loader(driver)

    except Exception as e:
        print(f"❌ Date entry failed: {e}")

 # ==========================
# CLICK SEARCH BUTTON
# ==========================
def click_search(driver, wait):
    print("Clicking Search button...")

    try:
        search_btn = wait.until(
            EC.element_to_be_clickable((By.ID, "btn_02366_BtnSearch_FINGLAccountView"))
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", search_btn)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", search_btn)
        wait_for_loader(driver)
        print("✓ Search button clicked successfully")

    except Exception as e:
        print(f"❌ Search button not found: {e}")

        # ==========================
# SCROLL PAGE DOWN
# ==========================
def scroll_page(driver, wait):
    print("Scrolling page down...")

    try:
        time.sleep(2)  # wait for search results to load

        # Scroll down smoothly to bottom
        driver.execute_script("""
            window.scrollTo({
                top: document.body.scrollHeight,
                behavior: 'smooth'
            });
        """)
        time.sleep(1)
        print("✓ Scrolled to bottom successfully")

    except Exception as e:
        print(f"❌ Scroll failed: {e}")

# ==========================
# GET CLOSING BALANCE
# ==========================
def get_closing_balance(driver, wait):
    print("Reading Closing Balance...")

    try:
        time.sleep(2)  # wait for results to fully render

        closing_balance_input = wait.until(
            EC.presence_of_element_located((By.ID, "intClossingBalance_FINGLAccountView"))
        )

        # Field is disabled — use JS to read value
        value = driver.execute_script("return arguments[0].value;", closing_balance_input)

        if value and value.strip():
            print(f"✓ Closing Balance: {value.strip()}")
            return value.strip()
        else:
            print("⚠️ Closing Balance field is empty")
            return None

    except Exception as e:
        print(f"❌ Could not read Closing Balance: {e}")
        return None
# ==========================
# RUN (callable from other scripts)
# ==========================
def run(date_str: str) -> str:
    """
    Run the GL CodeBase report for the given date and return the closing balance string.

    Args:
        date_str: Date in DD/MM/YYYY format (e.g. "31/08/2025")

    Returns:
        Closing balance as a string (e.g. "3,059,942,299.21"), or None on failure
    """
    driver, wait = erp_login()
    try:
        click_finance(driver, wait)
        click_gl_account_view(driver, wait)
        click_inquiry(driver, wait)
        enter_gl_code(driver, wait, gl_code="1846")
        enter_date_range(driver, wait, from_date=date_str, to_date=date_str)
        click_search(driver, wait)
        scroll_page(driver, wait)
        closing_balance = get_closing_balance(driver, wait)

        if closing_balance:
            print(f"\n{'='*40}")
            print(f"  GL Code      : 1846")
            print(f"  Period       : {date_str}")
            print(f"  Closing Bal  : {closing_balance}")
            print(f"{'='*40}")

        return closing_balance
    finally:
        driver.quit()
        print("✓ GL CodeBase Report completed")


# ==========================
# MAIN
# ==========================
if __name__ == "__main__":
    import sys
    date_str = sys.argv[1] if len(sys.argv) > 1 else "31/08/2025"
    closing_balance = run(date_str)
    if closing_balance:
        print(f"Closing Bal  : {closing_balance}")