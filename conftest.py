# conftest.py
# pytest reads this file automatically.
# It sets up the browser once for all tests and closes it at the end.

import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


@pytest.fixture(scope="session", autouse=True)
def reset_database():
    """
    Resets the database to a clean state before all tests run.
    This ensures tests are repeatable even if run multiple times.
    """
    try:
        requests.post("http://localhost:3000/api/reset-db", timeout=5)
        print("\n✅ Database reset to clean state.")
    except Exception as e:
        print(f"\n⚠️  Could not reset DB: {e}")


@pytest.fixture(scope="session")
def driver():
    """
    This fixture creates ONE Chrome browser for the entire test session.
    'scope="session"' means it's created once and shared across all test files.

    If you want a fresh browser for EACH test, change scope to "function".
    """

    # Chrome options — you can customize these
    chrome_options = Options()

    # Uncomment the next line if you want to run tests WITHOUT opening a visible browser window
    # (called "headless mode") — useful for running on a server
    # chrome_options.add_argument("--headless")

    # These options make Chrome more stable during testing
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    # webdriver-manager downloads the right ChromeDriver version automatically
    service = Service(ChromeDriverManager().install())

    # Create the Chrome browser instance
    driver = webdriver.Chrome(service=service, options=chrome_options)

    # Maximize the browser window
    driver.maximize_window()

    # Set implicit wait — Selenium will wait up to 5 seconds automatically
    # for elements to appear before throwing an error
    driver.implicitly_wait(5)

    # 'yield' gives the driver to the tests
    yield driver

    # Everything AFTER yield runs after all tests are done
    driver.quit()
    print("\nBrowser closed. All tests finished.")


@pytest.fixture(autouse=True)
def reset_between_tests(driver):
    """
    This fixture runs before and after EVERY individual test.
    It logs out between tests so each test starts fresh.
    'autouse=True' means it applies automatically without you calling it.
    """
    # Before each test: nothing special needed here
    yield
    # After each test: try to log out so the next test starts from a clean state
    try:
        driver.get("http://localhost:3000/logout")
    except Exception:
        pass  # It's okay if logout fails (e.g., test already logged out)