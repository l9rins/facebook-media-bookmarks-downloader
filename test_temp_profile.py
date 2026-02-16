import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

print("Testing Chrome initialization with a TEMPORARY profile...")
chrome_options = Options()
# Create a temp dir
temp_profile = os.path.join(os.getcwd(), "temp_chrome_profile")
if not os.path.exists(temp_profile):
    os.makedirs(temp_profile)

chrome_options.add_argument(f"--user-data-dir={temp_profile}")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

try:
    print(f"Using temp profile: {temp_profile}")
    print("Initializing driver (this might take a moment if it's downloading the manager)...")
    driver = webdriver.Chrome(options=chrome_options)
    print("SUCCESS! Chrome opened with temp profile.")
    driver.get("https://www.google.com")
    time.sleep(2)
    driver.quit()
except Exception as e:
    print(f"FAILED: {e}")
finally:
    import shutil
    # try to cleanup
    # shutil.rmtree(temp_profile, ignore_errors=True)
