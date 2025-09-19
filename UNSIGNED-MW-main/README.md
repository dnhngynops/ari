# Selenium Web Scraper

A simple and efficient web scraper using Selenium WebDriver, optimized for JSON output and database imports.

## 📁 Project Structure

```
├── scraper.py                    # Main scraper class
├── example.py                    # Simple example
├── README.md                     # This file
├── config/                       # Configuration files
│   ├── requirements.txt          # Python dependencies
│   └── settings.py              # Scraper settings
├── examples/                     # Example scripts
│   ├── simple_test.py           # Test if Selenium works
│   └── basic_scraping.py        # Basic data extraction
└── data/                         # Output directory (created automatically)
```

## 🚀 Quick Start

### Step 1: Install Dependencies
```bash
pip install -r config/requirements.txt
```

### Step 2: Test Selenium Setup
```bash
python examples/simple_test.py
```

### Step 3: Run Basic Scraping Example
```bash
python examples/basic_scraping.py
```

## 📦 Dependencies

- selenium==4.15.0
- beautifulsoup4==4.12.2
- requests==2.31.0
- lxml==4.9.3
- webdriver-manager==4.0.1
- python-dotenv==1.1.0
- pandas==2.2.3

## 🎯 Usage

```python
from scraper import WebScraper

# Initialize scraper
scraper = WebScraper(browser="chrome", headless=True)

try:
    # Navigate to a website
    scraper.navigate_to("https://example.com")
    
    # Wait for content to load
    scraper.wait_for_element(".content")
    
    # Extract data
    selectors = {
        "title": "h1",
        "description": ".description"
    }
    
    data = scraper.extract_data(selectors)
    
    # Save to JSON (database-friendly)
    scraper.save_data(data, "my_data.json", "json")
    
finally:
    scraper.close()
```

## 🔧 Configuration

Edit `config/settings.py` to customize:
- Default browser settings
- Timeout values
- Output formats (default: JSON)
- Database import settings

## 📋 Available Methods

- `navigate_to(url)` - Navigate to a URL
- `wait_for_element(selector)` - Wait for an element to load
- `find_element(selector)` - Find a single element
- `find_elements(selector)` - Find multiple elements
- `click_element(selector)` - Click an element
- `input_text(selector, text)` - Input text into a field
- `extract_data(selectors)` - Extract data using CSS selectors
- `save_data(data, filename, format)` - Save data to file
- `take_screenshot(filename)` - Take a screenshot
- `close()` - Close the browser

## 📊 Output

Data is saved to the `data/` directory in your chosen format:
- **JSON**: `data/filename.json` (recommended for database imports)
- **CSV**: `data/filename.csv`
- **Excel**: `data/filename.xlsx`
- **Screenshots**: `data/filename.png`

## 🗄️ Database Import Features

The scraper is optimized for database imports:
- **JSON Output**: Perfect for SQLite/PostgreSQL imports
- **Timestamps**: Automatic `scraped_at` timestamps
- **Source URLs**: Track where data came from
- **Metadata**: Summary files for tracking scraping sessions

## 🧪 Testing

Run the simple test to verify everything works:
```bash
python examples/simple_test.py
```

This will:
1. Initialize Chrome WebDriver
2. Navigate to a test page
3. Get page title and URL
4. Save test data as JSON
5. Take a screenshot
6. Close the browser

If this works, your Selenium setup is ready!

## 💡 Database Import Example

After scraping, your JSON will look like:
```json
[
  {
    "title": "Example Title",
    "description": "Example description",
    "scraped_at": "2024-01-15T10:30:00",
    "source_url": "https://example.com"
  }
]
```

Perfect for importing into SQLite or other databases! 