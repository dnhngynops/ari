"""
Configuration settings for the Selenium Web Scraper
"""

# Browser Configuration
DEFAULT_BROWSER = "chrome"  # Options: "chrome", "firefox"
DEFAULT_HEADLESS = True
DEFAULT_WINDOW_SIZE = (1920, 1080)

# Timeout Configuration
DEFAULT_TIMEOUT = 10  # seconds

# Output Configuration
DEFAULT_OUTPUT_FORMAT = "json"  # Options: "csv", "json", "excel" (JSON is best for DB imports)
DEFAULT_OUTPUT_DIR = "data"

# Screenshot Configuration
SCREENSHOT_DIR = "data/screenshots"
SCREENSHOT_FORMAT = "png"

# Database Import Settings
ADD_TIMESTAMP = True  # Add scraped_at timestamp to each record
ADD_SOURCE_URL = True  # Add source_url to each record
JSON_INDENT = 2  # Pretty print JSON for readability

# Chrome Options
CHROME_OPTIONS = [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu",
    "--disable-extensions",
    "--disable-infobars",
    "--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
]

# Firefox Options
FIREFOX_OPTIONS = [
    "--headless"  # Only used if headless=True
]

# User Agents (for rotation)
USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0"
] 