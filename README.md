# Instagram Category Messaging

This workspace is centered around three main files:

- `instagram_categories.xlsx`
- `send_message.py`
- `profile_id_extract.py`

## What Each File Does

### `instagram_categories.xlsx`
This is the master data file.

It contains Instagram profile URLs grouped by category in separate columns, for example:

- `cafe`
- `resturant`
- `bakery`
- `clothing`
- `plants`
- `gift`
- `skincare`
- `cosmetic`
- `handicraft`
- `natural`
- `chocolate`
- `sticker`

Each column contains Instagram profile URLs for that category.

### `send_message.py`
This script sends Instagram DMs using Selenium.

What it does:

- opens Instagram in Chrome
- logs in with the configured account
- reads profile URLs from `instagram_categories.xlsx`
- loads URLs only from the categories listed in `SELECTED_CATEGORIES`
- visits each profile
- clicks the `Message` button
- types and sends the message in `MESSAGE`

Main settings inside the file:

- `INSTAGRAM_USERNAME`
- `INSTAGRAM_PASSWORD`
- `EXCEL_FILE`
- `SELECTED_CATEGORIES`
- `MESSAGE`

Example category selection:

```python
SELECTED_CATEGORIES = [
    "cafe",
    "bakery",
    "gift",
]
```

### `profile_id_extract.py`
This script collects Instagram profile URLs from Google search results.

What it does:

- searches Google using category-based keywords
- scans result pages for Instagram links
- extracts and cleans the URLs
- saves grouped results to an output text file

This is the script you use to build raw URL lists before moving cleaned results into `instagram_categories.xlsx`.

## Basic Workflow

### 1. Collect profile URLs

Run `profile_id_extract.py` to gather Instagram profile URLs from Google.

```powershell
python profile_id_extract.py
```

### 2. Organize the URLs

Move the cleaned URLs into `instagram_categories.xlsx`, placing each type of business under its matching category column.

### 3. Choose categories to message

In `send_message.py`, update:

```python
SELECTED_CATEGORIES = [
    "cafe",
    "resturant",
]
```

### 4. Set your message

Edit:

```python
MESSAGE = """
Hi
"""
```

### 5. Run the DM sender

```powershell
python send_message.py
```

## Requirements

Install dependencies with:

```powershell
pip install -r requirements.txt
```

## Notes

- `send_message.py` currently reads directly from `instagram_categories.xlsx`.
- Category names in `SELECTED_CATEGORIES` must match the Excel headers.
- Hardcoded credentials are currently used in `send_message.py`; moving them to environment variables would be safer.
- Instagram and Google may show login checks, popups, or anti-bot interruptions during automation.
