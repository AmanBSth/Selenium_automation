from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from openpyxl import load_workbook
from pathlib import Path
import time
import random  # Import the random module

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 15)  # Explicit wait with 15 second timeout

INSTAGRAM_USERNAME = "your user_name"   # ← your real Instagram email
INSTAGRAM_PASSWORD = "your_password"

EXCEL_FILE = Path(r"Path to excel\instagram_categories.xlsx")
SELECTED_CATEGORIES = [
    "cafe",
    # "resturant",
    # "bakery",
]


def load_profiles_from_excel(excel_file, categories):
    """Load unique Instagram profile URLs from selected Excel columns."""
    workbook = load_workbook(excel_file, read_only=True, data_only=True)
    sheet = workbook.active

    header_map = {}
    for cell in sheet[1]:
        if cell.value:
            header_map[str(cell.value).strip().lower()] = cell.column

    profiles = []
    seen = set()

    for category in categories:
        column_index = header_map.get(category.strip().lower())
        if not column_index:
            print(f"Category not found in Excel: {category}")
            continue

        for row in range(2, sheet.max_row + 1):
            value = sheet.cell(row=row, column=column_index).value
            if not value:
                continue

            profile_url = str(value).strip().rstrip("/")
            if "instagram.com" not in profile_url.lower():
                continue

            if profile_url not in seen:
                seen.add(profile_url)
                profiles.append(profile_url)

    workbook.close()
    return profiles


TARGET_PROFILES = load_profiles_from_excel(EXCEL_FILE, SELECTED_CATEGORIES)
print(f"Loaded {len(TARGET_PROFILES)} profiles from categories: {', '.join(SELECTED_CATEGORIES)}")

# Message to send
MESSAGE = """
Hi
"""

# Function to generate random delay
def random_delay(min_seconds=2, max_seconds=5):
    """Generate a random delay between min_seconds and max_seconds."""
    time.sleep(random.uniform(min_seconds, max_seconds))

try:
    # Open Instagram login page
    driver.get("https://www.instagram.com/accounts/login/")
    
    # Wait for page to load and find username field using multiple possible selectors
    try:
        # Try finding by NAME first (old method)
        username_field = wait.until(EC.presence_of_element_located((By.NAME, "username")))
    except:
        try:
            # Try finding by CSS selector (input with type text)
            username_field = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='text']")))
        except:
            # Try finding by aria-label
            username_field = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[aria-label='Phone number, username, or email']")))
    
    # Find password field
    try:
        password_field = driver.find_element(By.NAME, "password")
    except:
        password_field = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='password']")))
    
    username_field.send_keys(INSTAGRAM_USERNAME)
    password_field.send_keys(INSTAGRAM_PASSWORD)
    password_field.send_keys(Keys.RETURN)  # Press Enter to log in
    random_delay(5, 10)  # Random delay for login to complete
    time.sleep(30)

    # Handle "Not Now" for Save Login Info popup (if it appears)
    try:
        not_now_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Not Now')]")
        not_now_button.click()
        random_delay(2, 4)  # Random delay after closing popup
    except Exception:
        pass  # If the popup doesn't appear, continue

    # Initialize a counter for tracking profiles processed
    profile_counter = 0

    # Iterate through each target profile
    for profile_url in TARGET_PROFILES:
        try:
            # Navigate to the target profile
            driver.get(profile_url)
            random_delay(4, 6)  # Random delay for profile page to load

            # Click the "Message" button - try multiple selectors
            try:
                message_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//div[contains(text(), 'Message')]")))
            except:
                try:
                    message_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Message')]")))
                except:
                    message_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "div[role='button']")))
            message_button.click()
            random_delay(4, 6)  # Random delay for message window to open

            # Handle "Not Now" for Notifications popup (if it appears)
            try:
                not_now_notification = driver.find_element(By.XPATH, "//button[contains(text(), 'Not Now')]")
                not_now_notification.click()
                random_delay(2, 4)  # Random delay after closing popup
            except Exception:
                pass  # If the popup doesn't appear, continue

            # Locate the message input field - try multiple selectors
            try:
                message_input = wait.until(EC.presence_of_element_located((By.XPATH, "//div[@aria-label='Message' and @role='textbox']")))
            except:
                try:
                    message_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[contenteditable='true'][role='textbox']")))
                except:
                    message_input = wait.until(EC.presence_of_element_located((By.XPATH, "//textarea[@placeholder='Message...']")))
            message_input.click()  # Focus on the message input field
            random_delay(1, 2)  # Random delay after focusing

            # Send message line by line to keep paragraph formatting
            for line in MESSAGE.split("\n"):
                message_input.send_keys(line)
                message_input.send_keys(Keys.SHIFT, Keys.RETURN)  # Add a new line
                random_delay(0.5, 1.5)  # Random delay between lines to mimic typing

            # Finally, send the message
            message_input.send_keys(Keys.RETURN)
            random_delay(2, 4)  # Random delay after sending the message
            print(f"Message sent to {profile_url}: {MESSAGE}")

            # Increment the profile counter
            profile_counter += 1

            # Pause after every 20 profiles
            if profile_counter % 5 == 0:
                print("Pausing for 10 seconds after sending messages to 20 profiles...")
                random_delay(3, 5)  # Pause for 10 seconds
                print("Resuming...")

        except Exception as e:
            print(f"Failed to send message to {profile_url}. Error: {e}")

finally:
    # Close the browser
    driver.quit()
