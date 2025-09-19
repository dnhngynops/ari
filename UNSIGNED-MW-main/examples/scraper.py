"""
Selenium Web Scraper
A simple and efficient web scraper using Selenium WebDriver
"""

import time
import json
import csv
import os
from typing import List, Dict, Any, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
import pandas as pd
from bs4 import BeautifulSoup
import undetected_chromedriver as uc


class WebScraper:
    """
    A simple web scraper using Selenium WebDriver
    """
    
    def __init__(self, 
                 browser: str = "chrome",
                 headless: bool = True,
                 timeout: int = 10,
                 window_size: tuple = (1920, 1080)):
        """
        Initialize the web scraper
        
        Args:
            browser (str): Browser to use ('chrome', 'firefox')
            headless (bool): Run browser in headless mode
            timeout (int): Wait timeout in seconds
            window_size (tuple): Browser window size (width, height)
        """
        self.browser = browser.lower()
        self.headless = headless
        self.timeout = timeout
        self.window_size = window_size
        self.driver = None
        self.wait = None
        
        self._setup_driver()
    
    def _setup_driver(self):
        """Setup the WebDriver with appropriate options"""
        try:
            if self.browser == "chrome":
                self.driver = self._setup_chrome_driver()
            elif self.browser == "firefox":
                self.driver = self._setup_firefox_driver()
            else:
                raise ValueError(f"Unsupported browser: {self.browser}")
            
            # Set window size
            self.driver.set_window_size(*self.window_size)
            
            # Setup explicit wait
            self.wait = WebDriverWait(self.driver, self.timeout)
            
            print(f"✅ {self.browser.capitalize()} WebDriver initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize {self.browser} WebDriver: {str(e)}")
            raise
    
    def _setup_chrome_driver(self):
        """Setup Chrome WebDriver using undetected-chromedriver"""
        try:
            # Use undetected-chromedriver for better compatibility
            options = uc.ChromeOptions()
            
            if self.headless:
                options.add_argument("--headless")
            
            # Chrome options for better performance
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-infobars")
            
            # Set user agent
            options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36")
            
            # Create undetected Chrome driver
            driver = uc.Chrome(options=options)
            
            return driver
            
        except Exception as e:
            print(f"❌ Failed to setup undetected Chrome driver: {str(e)}")
            # Fallback to regular Chrome driver
            print("🔄 Falling back to regular Chrome driver...")
            return self._setup_regular_chrome_driver()
    
    def _setup_regular_chrome_driver(self):
        """Fallback to regular Chrome WebDriver"""
        options = Options()
        
        if self.headless:
            options.add_argument("--headless")
        
        # Chrome options for better performance
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-infobars")
        
        # Set user agent
        options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36")
        
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)
    
    def _setup_firefox_driver(self):
        """Setup Firefox WebDriver"""
        options = FirefoxOptions()
        
        if self.headless:
            options.add_argument("--headless")
        
        service = Service(GeckoDriverManager().install())
        return webdriver.Firefox(service=service, options=options)
    
    def navigate_to(self, url: str):
        """
        Navigate to a URL
        
        Args:
            url (str): URL to navigate to
        """
        try:
            print(f"🌐 Navigating to: {url}")
            self.driver.get(url)
            print("✅ Navigation successful")
            
        except Exception as e:
            print(f"❌ Navigation failed: {str(e)}")
            raise
    
    def wait_for_element(self, selector: str, by: By = By.CSS_SELECTOR, timeout: Optional[int] = None):
        """
        Wait for an element to be present on the page
        
        Args:
            selector (str): Element selector
            by (By): Locator strategy
            timeout (int, optional): Custom timeout
        """
        wait_time = timeout or self.timeout
        
        try:
            element = self.wait.until(EC.presence_of_element_located((by, selector)))
            return element
        except TimeoutException:
            print(f"⏰ Timeout waiting for element: {selector}")
            raise
    
    def find_element(self, selector: str, by: By = By.CSS_SELECTOR):
        """
        Find a single element
        
        Args:
            selector (str): Element selector
            by (By): Locator strategy
            
        Returns:
            WebElement: Found element
        """
        try:
            return self.driver.find_element(by, selector)
        except NoSuchElementException:
            print(f"❌ Element not found: {selector}")
            raise
    
    def find_elements(self, selector: str, by: By = By.CSS_SELECTOR):
        """
        Find multiple elements
        
        Args:
            selector (str): Element selector
            by (By): Locator strategy
            
        Returns:
            List[WebElement]: List of found elements
        """
        try:
            return self.driver.find_elements(by, selector)
        except NoSuchElementException:
            print(f"❌ No elements found: {selector}")
            return []
    
    def click_element(self, selector: str, by: By = By.CSS_SELECTOR, wait_after: float = 1.0):
        """
        Click an element
        
        Args:
            selector (str): Element selector
            by (By): Locator strategy
            wait_after (float): Seconds to wait after clicking
        """
        try:
            element = self.find_element(selector, by)
            element.click()
            time.sleep(wait_after)
            print(f"✅ Clicked element: {selector}")
        except Exception as e:
            print(f"❌ Failed to click element {selector}: {str(e)}")
            raise
    
    def input_text(self, selector: str, text: str, by: By = By.CSS_SELECTOR, clear_first: bool = True):
        """
        Input text into an element
        
        Args:
            selector (str): Element selector
            text (str): Text to input
            by (By): Locator strategy
            clear_first (bool): Clear the field before typing
        """
        try:
            element = self.find_element(selector, by)
            
            if clear_first:
                element.clear()
            
            element.send_keys(text)
            print(f"✅ Input text into: {selector}")
        except Exception as e:
            print(f"❌ Failed to input text into {selector}: {str(e)}")
            raise
    
    def get_page_source(self) -> str:
        """Get the current page source"""
        return self.driver.page_source
    
    def get_current_url(self) -> str:
        """Get the current URL"""
        return self.driver.current_url
    
    def get_page_title(self) -> str:
        """Get the current page title"""
        return self.driver.title
    
    def scroll_to_bottom(self, pause_time: float = 2.0):
        """
        Scroll to the bottom of the page
        
        Args:
            pause_time (float): Time to pause after scrolling
        """
        try:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(pause_time)
            print("✅ Scrolled to bottom of page")
        except Exception as e:
            print(f"❌ Failed to scroll to bottom: {str(e)}")
            raise
    
    def take_screenshot(self, filename: str = "screenshot.png"):
        """
        Take a screenshot
        
        Args:
            filename (str): Name of the screenshot file
        """
        try:
            # Create data directory if it doesn't exist
            os.makedirs("data", exist_ok=True)
            filepath = os.path.join("data", filename)
            
            self.driver.save_screenshot(filepath)
            print(f"📸 Screenshot saved: {filepath}")
        except Exception as e:
            print(f"❌ Failed to take screenshot: {str(e)}")
            raise
    
    def extract_data(self, selectors: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Extract data using CSS selectors
        
        Args:
            selectors (Dict[str, str]): Dictionary of field names and their CSS selectors
            
        Returns:
            List[Dict[str, Any]]: Extracted data
        """
        data = []
        
        try:
            # Find all container elements (assuming they share a common parent)
            # You might need to adjust this based on your target website
            container_selector = list(selectors.values())[0].split()[0]  # Get first part of first selector
            containers = self.find_elements(container_selector)
            
            for container in containers:
                item_data = {}
                
                for field_name, selector in selectors.items():
                    try:
                        # Try to find element within the container
                        element = container.find_element(By.CSS_SELECTOR, selector)
                        item_data[field_name] = element.text.strip()
                    except NoSuchElementException:
                        item_data[field_name] = ""
                
                data.append(item_data)
            
            print(f"✅ Extracted {len(data)} items")
            return data
            
        except Exception as e:
            print(f"❌ Failed to extract data: {str(e)}")
            raise
    
    def save_data(self, data: List[Dict[str, Any]], filename: str, format: str = "csv"):
        """
        Save extracted data to a file
        
        Args:
            data (List[Dict[str, Any]]): Data to save
            filename (str): Output filename
            format (str): Output format ('csv', 'json', 'excel')
        """
        try:
            # Create data directory if it doesn't exist
            os.makedirs("data", exist_ok=True)
            filepath = os.path.join("data", filename)
            
            if format.lower() == "csv":
                if data:
                    df = pd.DataFrame(data)
                    df.to_csv(filepath, index=False)
                    print(f"💾 Data saved to CSV: {filepath}")
                else:
                    print("⚠️  No data to save")
                    
            elif format.lower() == "json":
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                print(f"💾 Data saved to JSON: {filepath}")
                
            elif format.lower() == "excel":
                if data:
                    df = pd.DataFrame(data)
                    df.to_excel(filepath, index=False)
                    print(f"💾 Data saved to Excel: {filepath}")
                else:
                    print("⚠️  No data to save")
                    
            else:
                raise ValueError(f"Unsupported format: {format}")
                
        except Exception as e:
            print(f"❌ Failed to save data: {str(e)}")
            raise
    
    def close(self):
        """Close the browser and clean up"""
        if self.driver:
            self.driver.quit()
            print("🔒 Browser closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close() 