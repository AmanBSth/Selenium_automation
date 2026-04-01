from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import urllib.parse
import random

# Configure Chrome options for anti-detection
chrome_options = Options()
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)
chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 15)

NUM_PAGES = 3

# Remove webdriver flag
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

# List of Categories
cafes = [
    "cafes", "resturants", "hotels", "bakeries", "bookstores", "gyms", "salons", "spas", "boutiques",
]

# Dictionary to store unique Instagram profile URLs by categoies
cafe_urls = {cafe: set() for cafe in cafes}

# Function to generate Google search URLs dynamically
def generate_google_search_url(cafe):
    query = f"{cafe} online nepal Instagram Profile"
    encoded_query = urllib.parse.quote_plus(query)  # Encode query for URL format
    return f"https://www.google.com/search?q={encoded_query}"

# Function to extract and save unique Instagram profile URLs
def extract_instagram_urls(cafe):
    try:
        search_url = generate_google_search_url(cafe)
        driver.get(search_url)
        
        # Random delay to mimic human behavior
        time.sleep(random.uniform(3, 6))
        
        # Handle cookie consent if present
        try:
            accept_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Accept') or contains(., 'I agree') or contains(., 'Accept all')]")))
            accept_btn.click()
            time.sleep(2)
        except:
            pass  # No cookie consent popup
        
        def process_page():
            # Try multiple selectors for Google search results
            selectors = [
                "div.g a",  # Standard search result
                "a[href*='instagram.com']",  # Any link containing instagram.com
                "div.yuRUbf > a",  # New Google structure
                "a[jsname='UWckNb']",  # Another Google structure
            ]
            
            for selector in selectors:
                try:
                    links = driver.find_elements(By.CSS_SELECTOR, selector)
                    for link in links:
                        try:
                            url = link.get_attribute("href")
                            if url and "instagram.com" in url:
                                # Clean the URL
                                base_url = url.split("/p/")[0].split("?")[0].rstrip("/")
                                if base_url not in cafe_urls[cafe]:
                                    cafe_urls[cafe].add(base_url)
                                    print(f"Found Instagram profile for {cafe}: {base_url}")
                        except Exception as e:
                            pass
                except Exception:
                    continue
        
        # Process the first page
        process_page()
        
        # Navigate through pages 2 to NUM_PAGES
        for page in range(2, NUM_PAGES + 1):
            try:
                # Try multiple selectors for pagination - Google's "Next" button approach
                next_button = None
                pagination_selectors = [
                    # Next button with aria-label
                    ("css", "a#pnnext"),
                    ("css", "a[aria-label='Next page']"),
                    ("css", "a[aria-label='Next']"),
                    ("xpath", "//a[@id='pnnext']"),
                    ("xpath", "//a[contains(@aria-label, 'Next')]"),
                    ("xpath", "//span[contains(text(), 'Next')]/parent::a"),
                    # Page number buttons
                    ("css", f"a[aria-label='Page {page}']"),
                    ("xpath", f"//a[@aria-label='Page {page}']"),
                    # URL-based navigation
                    ("css", f"a[href*='start={(page-1)*10}']"),
                    ("xpath", f"//a[contains(@href, 'start={(page-1)*10}')]"),
                ]
                
                for selector_type, sel in pagination_selectors:
                    try:
                        if selector_type == "xpath":
                            next_button = wait.until(EC.element_to_be_clickable((By.XPATH, sel)))
                        else:
                            next_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sel)))
                        if next_button:
                            print(f"Found pagination button for page {page}")
                            break
                    except:
                        continue
                
                if next_button:
                    # Scroll to button first
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_button)
                    time.sleep(1)
                    next_button.click()
                    time.sleep(random.uniform(4, 7))
                    process_page()
                else:
                    print(f"No more pages available for {cafe}")
                    break
            except Exception as e:
                print(f"Error navigating to page {page} for {cafe}: {e}")
                break
    except Exception as e:
        print(f"Error extracting URLs for {cafe}: {e}")

for cafe in cafes:
    extract_instagram_urls(cafe)

# Save results to a file
with open("lists.txt", "w", encoding="utf-8") as file:
    for cafe, urls in cafe_urls.items():
        file.write(f"=== {cafe} ===\n")
        for url in urls:
            file.write(url + "\n")
        file.write("\n")

# Close the browser
driver.quit()