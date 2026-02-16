import os
import sys
import time
import random
import subprocess
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
import yt_dlp

# ==============================================================================
# USER CONFIGURATION
# ==============================================================================
# Stage 1: Uses a DEDICATED automation profile (no conflict with your open Chrome)
SELENIUM_PROFILE = os.path.join(os.getcwd(), ".fb_session")

# Stage 2: yt-dlp reads cookies from your REAL Chrome profile (must be closed)
CHROME_USER_DATA = r"C:\Users\Mark Lorenz\AppData\Local\Google\Chrome\User Data"
CHROME_PROFILE   = "Default"

# Where to save the links temporarily
LINKS_FILE = "fb_links_to_download.txt"

# Where to save the videos
DOWNLOAD_FOLDER = os.path.join(os.path.expanduser("~"), "Downloads", "FB_Saved_Archive")

MAX_SCROLLS  = 50
SCROLL_PAUSE = 2
# ==============================================================================


def stage_1_extract_links():
    """
    Opens a SEPARATE Chrome session (won't conflict with your open browser),
    scrolls through /saved, extracts all video links, saves to a text file.
    """
    print("\n" + "="*60)
    print(" STAGE 1: THE SCOUT — Extracting Links")
    print("="*60)

    # Kill any stale chromedriver processes
    subprocess.run("taskkill /F /IM chromedriver.exe /T",
                   shell=True, capture_output=True)
    time.sleep(1)

    opts = ChromeOptions()
    opts.add_argument(f"--user-data-dir={SELENIUM_PROFILE}")
    opts.add_argument("--profile-directory=Default")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option('useAutomationExtension', False)

    try:
        driver = webdriver.Chrome(options=opts)
    except Exception as e:
        print(f"[!] Chrome failed to open: {e}")
        sys.exit(1)

    try:
        driver.get("https://www.facebook.com/saved")

        print("\n" + "!"*60)
        print("  ACTION REQUIRED:")
        print("  1. If this is your first run, LOG IN to Facebook now.")
        print("  2. Make sure you can see your Saved items.")
        print("  3. Come back here and press ENTER.")
        print("!"*60)
        input(">>> Press ENTER when ready...")

        # Scroll to load all saved items
        print(f"\n[*] Scrolling up to {MAX_SCROLLS} times...")
        prev_h = driver.execute_script("return document.body.scrollHeight")

        for i in range(MAX_SCROLLS):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(SCROLL_PAUSE)
            new_h = driver.execute_script("return document.body.scrollHeight")
            if new_h == prev_h:
                driver.execute_script("window.scrollBy(0, -200)")
                time.sleep(1)
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)
                if driver.execute_script("return document.body.scrollHeight") == prev_h:
                    break
            prev_h = new_h
            print(f"    Scroll {i+1}/{MAX_SCROLLS}")

        # Extract links
        print("\n[*] Extracting links...")
        links = set()
        elements = driver.find_elements(By.TAG_NAME, 'a')

        for elem in elements:
            try:
                href = elem.get_attribute('href')
                if not href:
                    continue
                hl = href.lower()
                if any(x in hl for x in ['/reel/', '/watch/', '/videos/', '/posts/', 'story.php']):
                    clean = href.split('?')[0]
                    if '/reel/' in hl or '/videos/' in hl:
                        links.add(clean)
                    else:
                        links.add(href)
            except Exception:
                pass

        print(f"[+] Found {len(links)} links.")

        with open(LINKS_FILE, 'w', encoding='utf-8') as f:
            for link in sorted(links):
                f.write(link + '\n')

        print(f"[*] Links saved to {LINKS_FILE}")

    finally:
        print("[*] Closing Scout browser...")
        driver.quit()
        time.sleep(2)


def stage_2_download():
    """
    Uses yt-dlp to download the extracted links.
    Reads cookies from the user's REAL Chrome profile (must be closed).
    """
    print("\n" + "="*60)
    print(" STAGE 2: THE HEAVY LIFTER — Downloading")
    print("="*60)

    if not os.path.exists(LINKS_FILE):
        print("[!] No links file found. Run Stage 1 first.")
        return

    with open(LINKS_FILE, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]

    if not urls:
        print("[!] Link file is empty. Nothing to download.")
        return

    print(f"[*] {len(urls)} links to process.")
    print(f"[*] Download folder: {DOWNLOAD_FOLDER}")

    # ──────────────────────────────────────────────────────────────
    # IMPORTANT: Close your normal Chrome browser NOW so that
    # yt-dlp can read the cookies from your profile.
    # ──────────────────────────────────────────────────────────────
    print("\n" + "!"*60)
    print("  IMPORTANT: Please CLOSE your normal Chrome browser now!")
    print("  yt-dlp needs to read your login cookies.")
    print("!"*60)
    input(">>> Press ENTER once Chrome is closed...")

    # Kill any remaining Chrome to be safe
    subprocess.run("taskkill /F /IM chrome.exe /T",
                   shell=True, capture_output=True)
    time.sleep(3)

    ydl_opts = {
        'outtmpl': os.path.join(DOWNLOAD_FOLDER, '%(uploader)s_%(id)s.%(ext)s'),
        'format': 'best',
        'ignoreerrors': True,
        'no_warnings': True,
        'quiet': False,
        'cookiesfrombrowser': ('chrome', CHROME_PROFILE, None, CHROME_USER_DATA),
    }

    success = 0
    fail = 0

    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] {url}")
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                result = ydl.download([url])
                if result == 0:
                    success += 1
                else:
                    fail += 1
        except Exception as e:
            print(f"    Error: {str(e)[:120]}")
            fail += 1
        time.sleep(random.uniform(1, 3))

    print("\n" + "="*60)
    print(f"  COMPLETE!")
    print(f"  Downloaded : {success}")
    print(f"  Failed     : {fail}")
    print(f"  Folder     : {DOWNLOAD_FOLDER}")
    print("="*60)


if __name__ == "__main__":
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

    # Stage 1: Scout (uses dedicated profile — no conflict)
    stage_1_extract_links()

    # Stage 2: Download (reads from real Chrome cookies)
    stage_2_download()
