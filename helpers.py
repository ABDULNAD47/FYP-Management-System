# helpers.py
# Reusable helper functions for FYP Selenium tests

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "http://localhost:3000"   # Node.js Express server port
TIMEOUT = 10                    # How many seconds to wait for elements to appear


def go_to(driver, path):
    """
    Navigate to a page. Example: go_to(driver, "/login")
    """
    driver.get(BASE_URL + path)


def wait_for_element(driver, by, value, timeout=TIMEOUT):
    """
    Wait until an element appears on the page, then return it.
    Prevents errors when pages take time to load.
    """
    wait = WebDriverWait(driver, timeout)
    return wait.until(EC.visibility_of_element_located((by, value)))


def wait_for_clickable(driver, by, value, timeout=TIMEOUT):
    """
    Wait until an element is clickable (visible AND enabled), then return it.
    Use this before clicking buttons.
    """
    wait = WebDriverWait(driver, timeout)
    return wait.until(EC.element_to_be_clickable((by, value)))


def wait_for_text(driver, by, value, text, timeout=TIMEOUT):
    """
    Wait until an element contains specific text.
    """
    wait = WebDriverWait(driver, timeout)
    return wait.until(EC.text_to_be_present_in_element((by, value), text))


def login(driver, username, password):
    """
    Log in to the FYP system with given credentials.
    Returns True if login was successful (redirected to Dashboard).
    """
    go_to(driver, "/login")

    # Clear fields first in case there's leftover text, then type credentials
    username_field = wait_for_element(driver, By.ID, "username")
    username_field.clear()
    username_field.send_keys(username)

    password_field = driver.find_element(By.ID, "password")
    password_field.clear()
    password_field.send_keys(password)

    driver.find_element(By.ID, "loginBtn").click()

    # Wait for dashboard to confirm login succeeded
    try:
        WebDriverWait(driver, TIMEOUT).until(EC.title_contains("Dashboard"))
        return True
    except Exception:
        return False


def login_as_admin(driver):
    """Shortcut: log in as admin user."""
    return login(driver, "admin", "admin123")


def login_as_coordinator(driver):
    """Shortcut: log in as coordinator."""
    return login(driver, "coordinator", "coord123")


def login_as_supervisor(driver):
    """Shortcut: log in as supervisor."""
    return login(driver, "supervisor", "sup123")


def login_as_examiner(driver):
    """Shortcut: log in as examiner."""
    return login(driver, "examiner", "exam123")


def logout(driver):
    """
    Log out from the system.
    Adjust the element ID or URL to match your app.
    """
    try:
        go_to(driver, "/logout")  # Or click a logout button if your app has one
    except Exception:
        pass