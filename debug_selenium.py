from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

print("Checking Chrome version and driver...")
try:
    path = ChromeDriverManager().install()
    print(f"Driver installed at: {path}")
    
    # Try initializing without options first to see if it works
    print("Attempting to open a clean Chrome window (no profile)...")
    service = Service(path)
    driver = webdriver.Chrome(service=service)
    print("Success! Clean Chrome opened.")
    time.sleep(2)
    driver.quit()
except Exception as e:
    print(f"Error: {e}")
