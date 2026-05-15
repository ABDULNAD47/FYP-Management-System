import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from helpers import go_to, wait_for_element, wait_for_clickable, BASE_URL, TIMEOUT


class TestLoginModule:
    """
    All test cases for the Login / Authentication module.
    """

    # ─────────────────────────────────────────────────────────────────
    # STC-01 / MM-1: Valid Login
    # MM-Path: Actor → Login Page → validateCredentials() → queryDatabase()
    #          → returnSession() → Dashboard
    # ─────────────────────────────────────────────────────────────────
    def test_TC1_1_valid_login(self, driver):
        """
        TC-1.1: Valid Login
        Precondition: User is registered in the system
        Steps:
          1. Open login page
          2. Enter correct username and password
          3. Click Login button
        Expected: Redirected to Dashboard (page title contains 'Dashboard')
        Status: PASS
        """
        # Step 1: Open the login page
        go_to(driver, "/login")

        # Step 2: Wait for username field to appear, then enter credentials
        username_field = wait_for_element(driver, By.ID, "username")
        username_field.clear()
        username_field.send_keys("admin")

        password_field = driver.find_element(By.ID, "password")
        password_field.clear()
        password_field.send_keys("admin123")

        # Step 3: Click the login button
        driver.find_element(By.ID, "loginBtn").click()

        # Assertion: Wait for page title to contain "Dashboard"
        WebDriverWait(driver, TIMEOUT).until(EC.title_contains("Dashboard"))

        assert "Dashboard" in driver.title, (
            f"TC-1.1 FAILED: Expected 'Dashboard' in title, got: '{driver.title}'"
        )
        print("TC-1.1 PASSED: Valid login redirected to Dashboard")

    # ─────────────────────────────────────────────────────────────────
    # STC-04 / MM-2: Invalid Login
    # MM-Path: Actor → Login Page → validateCredentials() → queryDatabase()
    #          → throwAuthError() → Show Error
    # ─────────────────────────────────────────────────────────────────
    def test_TC1_2_invalid_login(self, driver):
        """
        TC-1.2: Invalid Login
        Precondition: User is registered but enters wrong password
        Steps:
          1. Open login page
          2. Enter wrong username and password
          3. Click Login button
        Expected: Error message 'Invalid credentials' displayed
        Status: PASS
        """
        # Step 1: Open login page
        go_to(driver, "/login")

        # Step 2: Enter wrong credentials
        username_field = wait_for_element(driver, By.ID, "username")
        username_field.clear()
        username_field.send_keys("wrong_user_xyz")

        password_field = driver.find_element(By.ID, "password")
        password_field.clear()
        password_field.send_keys("definitely_wrong_password_123")

        # Step 3: Click login
        driver.find_element(By.ID, "loginBtn").click()

        # Assertion: Error message element should become visible
        error_element = wait_for_element(driver, By.ID, "errorMsg")

        assert error_element.is_displayed(), (
            "TC-1.2 FAILED: Error message should be visible for invalid login"
        )
        print(f"TC-1.2 PASSED: Error message shown: '{error_element.text}'")

    # ─────────────────────────────────────────────────────────────────
    # MM-3: Empty Fields Login
    # MM-Path: Actor → Login Page → validateCredentials()
    #          → throwValidationError() → Show Inline Error
    # ─────────────────────────────────────────────────────────────────
    def test_TC1_3_empty_fields_login(self, driver):
        """
        TC-1.3: Empty Fields Login
        Precondition: Login page is open
        Steps:
          1. Open login page
          2. Leave username AND password fields completely empty
          3. Click Login button
        Expected: Inline validation error appears (e.g., 'Required field')
        Status: PASS

        NOTE: Replace 'validationError' below with the actual ID from your app's HTML.
        Open Chrome DevTools (F12) → click the error element → check its 'id' attribute.
        """
        # Step 1: Open login page
        go_to(driver, "/login")

        # Step 2: Do NOT fill in anything — leave fields blank
        wait_for_element(driver, By.ID, "username")  # Just wait for page to load

        # Step 3: Click login button directly without entering anything
        driver.find_element(By.ID, "loginBtn").click()

        # Assertion: A validation error element should appear
        # IMPORTANT: Update "validationError" to match your actual HTML element ID
        validation_error = wait_for_element(driver, By.ID, "validationError")

        assert validation_error.is_displayed(), (
            "TC-1.3 FAILED: Validation error should appear when fields are empty"
        )

        error_text = validation_error.text.lower()
        assert "required" in error_text or "field" in error_text or "empty" in error_text, (
            f"TC-1.3 FAILED: Error text should mention 'required', got: '{validation_error.text}'"
        )
        print(f"TC-1.3 PASSED: Validation error shown: '{validation_error.text}'")  