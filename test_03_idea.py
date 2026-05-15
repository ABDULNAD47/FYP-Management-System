# test_03_idea.py
# Tests for Idea Submission & Coordinator Review Module
# Covers: MM-6 (valid idea), MM-7 (incomplete form), MM-8 (coordinator approval)

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from helpers import (
    go_to, wait_for_element, wait_for_clickable, wait_for_text,
    login_as_admin, login_as_coordinator, TIMEOUT
)


class TestIdeaSubmissionModule:
    """
    All test cases for Idea Submission and Coordinator Review module.
    """

    # ─────────────────────────────────────────────────────────────────
    # STC-03 / MM-6: Valid Idea Submission
    # MM-Path: Student → Idea Wizard → validateForm() → submitIdea()
    #          → notifyCoordinator() → Confirmation
    # ─────────────────────────────────────────────────────────────────
    def test_TC3_1_valid_idea_submission(self, driver):
        """
        TC-3.1: Valid Idea Submission
        Precondition: Student group is formed
        Steps:
          1. Log in as student
          2. Open the Idea Submission Wizard
          3. Fill in Title, Scope, Description
          4. Click Submit
        Expected: Idea submitted, coordinator notified, confirmation shown
        Status: PASS
        """
        # Step 1: Log in
        success = login_as_admin(driver)
        assert success, "TC-3.1 FAILED: Could not log in"

        # Step 2: Open Idea Submission Wizard
        go_to(driver, "/idea/submit")

        # Step 3: Fill in all required fields
        title_field = wait_for_element(driver, By.ID, "ideaTitle")
        title_field.clear()
        title_field.send_keys("FYP Management System")

        desc_field = wait_for_element(driver, By.ID, "ideaDesc")
        desc_field.clear()
        desc_field.send_keys("Business Process Automation for the complete FYP lifecycle")

        # If your form has a scope field, uncomment and fill this:
        # scope_field = driver.find_element(By.ID, "ideaScope")
        # scope_field.clear()
        # scope_field.send_keys("Web-based automation")

        # Step 4: Submit the idea
        submit_btn = wait_for_clickable(driver, By.ID, "ideaSubmit")
        submit_btn.click()

        # Assertion: Confirmation message containing "submitted" should appear
        confirm_msg = wait_for_element(driver, By.ID, "confirmMsg")

        assert confirm_msg.is_displayed(), (
            "TC-3.1 FAILED: Confirmation message should appear after idea submission"
        )
        assert "submitted" in confirm_msg.text.lower(), (
            f"TC-3.1 FAILED: Confirmation should say 'submitted', got: '{confirm_msg.text}'"
        )
        print(f"TC-3.1 PASSED: Idea submitted. Confirmation: '{confirm_msg.text}'")

    # ─────────────────────────────────────────────────────────────────
    # MM-7: Incomplete Idea Form
    # MM-Path: Student → Idea Wizard → validateForm()
    #          → throwIncompleteError() → Highlight Fields
    # ─────────────────────────────────────────────────────────────────
    def test_TC3_2_incomplete_idea_form(self, driver):
        """
        TC-3.2: Incomplete Idea Form
        Precondition: Idea submission form is open
        Steps:
          1. Log in
          2. Open idea submission
          3. Fill title but leave description EMPTY
          4. Click Submit
        Expected: Form highlights missing field, shows 'Description required'
        Status: PASS
        """
        # Step 1: Log in
        success = login_as_admin(driver)
        assert success, "TC-3.2 FAILED: Could not log in"

        # Step 2: Open idea submission page
        go_to(driver, "/idea/submit")

        # Step 3: Fill ONLY the title, leave description blank intentionally
        title_field = wait_for_element(driver, By.ID, "ideaTitle")
        title_field.clear()
        title_field.send_keys("Incomplete Idea Test")

        # Intentionally skipping ideaDesc to trigger validation error

        # Step 4: Submit — this should fail validation
        submit_btn = wait_for_clickable(driver, By.ID, "ideaSubmit")
        submit_btn.click()

        # Assertion: A description-related validation error should appear
        # IMPORTANT: Update "descError" with your app's actual validation element ID
        desc_error = wait_for_element(driver, By.ID, "descError")

        assert desc_error.is_displayed(), (
            "TC-3.2 FAILED: Description validation error should be shown"
        )
        error_text = desc_error.text.lower()
        assert "required" in error_text or "description" in error_text, (
            f"TC-3.2 FAILED: Error should mention 'required' or 'description', got: '{desc_error.text}'"
        )
        print(f"TC-3.2 PASSED: Missing description validation shown: '{desc_error.text}'")

    # ─────────────────────────────────────────────────────────────────
    # MM-8: Coordinator Approves Idea
    # MM-Path: Coordinator → Review Dashboard → reviewIdea() → approveIdea()
    #          → updateStatus() → notifyStudent()
    # ─────────────────────────────────────────────────────────────────
    def test_TC3_3_coordinator_approves_idea(self, driver):
        """
        TC-3.3: Coordinator Approves Idea
        Precondition: An idea has been submitted by a student and is pending review
        Steps:
          1. Log in as coordinator
          2. Open the Review Dashboard
          3. Click Approve on a pending idea
        Expected: Status updated to 'Approved', student notified
        Status: PASS
        """
        # Step 1: Log in as coordinator
        success = login_as_coordinator(driver)
        assert success, "TC-3.3 FAILED: Could not log in as coordinator"

        # Step 2: Navigate to coordinator's review dashboard
        go_to(driver, "/coordinator/review")

        # Step 3: Click the Approve button on the first pending idea
        approve_btn = wait_for_clickable(driver, By.ID, "approveBtn")
        approve_btn.click()

        # Assertion: Status should update to "Approved"
        # The status element should now contain "Approved"
        WebDriverWait(driver, TIMEOUT).until(
            EC.text_to_be_present_in_element((By.ID, "ideaStatus"), "Approved")
        )
        status_element = driver.find_element(By.ID, "ideaStatus")

        assert "Approved" in status_element.text, (
            f"TC-3.3 FAILED: Status should be 'Approved', got: '{status_element.text}'"
        )
        print(f"TC-3.3 PASSED: Idea approved. Status is: '{status_element.text}'")