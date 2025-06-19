# 🎯 ARI Project Standards

## Chrome Driver Standards
✅ **ALWAYS use `ChromeDriverManager`** from `src/utils/chrome_driver_manager.py`
✅ **USE SYSTEM Chrome profile** (has Google/Spotify login) 
✅ **NEVER create Chrome drivers directly** in individual scripts
✅ **ALWAYS test with single window first** before implementing

```python
# ✅ CORRECT WAY - Use system profile with logins
from src.utils.chrome_driver_manager import ChromeDriverManager

with ChromeDriverManager(use_project_profile=False) as manager:  # System profile!
    driver = manager.get_driver()
    # Your code here - already logged into Google & Spotify!

# ❌ WRONG WAY - Don't do this!
from selenium import webdriver
driver = webdriver.Chrome()  # NO!
```

## CRITICAL: Profile Settings
🔑 **ALWAYS use `use_project_profile=False`** for authenticated scraping
- System profile = Your actual Chrome with Google/Spotify login ✅
- Project profile = Empty profile, no logins ❌

## Testing Standards
✅ **Test core logic first** before applying to project
✅ **Use comprehensive tests** like `test_selenium_credit_scraper.py`
✅ **Check these items** in every Chrome driver test:
- [ ] Single window only
- [ ] Spotify login working 
- [ ] Google login working (no CAPTCHA)
- [ ] Proper cleanup
- [ ] No leftover Chrome processes

## File Organization Standards
✅ **Shared utilities** go in `src/utils/`
✅ **Tests** go in `tests/` with descriptive names
✅ **Each scraper** uses the same Chrome driver manager

## Before Making Changes
1. ✅ Test your logic with the test script first
2. ✅ Update this standards file if needed
3. ✅ Apply changes consistently across project
4. ✅ Test again to make sure nothing broke

## Code Review Checklist
Before considering any Chrome driver code "done":
- [ ] Uses ChromeDriverManager with `use_project_profile=False`
- [ ] Passes all 5 tests in the test script
- [ ] Has proper error handling
- [ ] Cleans up resources properly
- [ ] No hardcoded Chrome options (use manager)
- [ ] Google login verified manually
- [ ] Spotify login verified manually 