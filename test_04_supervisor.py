# test_04_supervisor.py
# Tests for Supervisor Assignment & Consent Module
# Covers: MM-9 (send request), MM-10 (accept consent), MM-11 (reject consent)

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from helpers import (
    go_to, wait_for_element, wait_for_clickable,
    login_as_admin, login_as_supervisor, TIMEOUT
)


class TestSupervisorConsentModule:
    """
    All test cases for Supervisor Assignment & Consent module.
    """

    # ─────────────────────────────────────────────────────────────────
    # STC-05 / MM-9: Send Supervisor Consent Request
    # MM-Path: Student → Supervisor List → selectSupervisor()
    #          → sendConsentRequest() → notifySupervisor() → Pending
    # ─────────────────────────────────────────────────────────────────
    def test_TC4_1_send_supervisor_consent_request(self, driver):
        """
        TC-4.1: Send Supervisor Consent Request
        Precondition: Idea has been approved by coordinator
        Steps:
          1. Log in as student
          2. Open supervisor list
          3. Click on the supervisor list to expand/open it
          4. Select supervisor with data-id 'sup01'
          5. Click 'Send Request'
        Expected: Status shows 'Pending'
        Status: PASS
        """
        # Step 1: Log in as student (using admin for testing)
        success = login_as_admin(driver)
        assert success, "TC-4.1 FAILED: Could not log in"

        # Step 2: Navigate to the supervisors page
        go_to(driver, "/supervisors")

        # Step 3: Click on the supervisor list container to open/expand it
        supervisor_list = wait_for_clickable(driver, By.ID, "supervisorList")
        supervisor_list.click()

        # Step 4: Select a specific supervisor using XPath with data-id attribute
        # This selects the <li> element that has data-id="sup01"
        specific_supervisor = wait_for_clickable(
            driver,
            By.XPATH,
            "//li[@data-id='sup01']"
        )
        specific_supervisor.click()

        # Step 5: Click the Send Request button
        send_btn = wait_for_clickable(driver, By.ID, "sendRequest")
        send_btn.click()

        # Assertion: Status badge should now show "Pending"
        WebDriverWait(driver, TIMEOUT).until(
            EC.text_to_be_present_in_element((By.ID, "statusBadge"), "Pending")
        )
        status_badge = driver.find_element(By.ID, "statusBadge")

        assert status_badge.text == "Pending", (
            f"TC-4.1 FAILED: Status should be 'Pending', got: '{status_badge.text}'"
        )
        print(f"TC-4.1 PASSED: Consent request sent. Status: '{status_badge.text}'")

    # ─────────────────────────────────────────────────────────────────
    # MM-10: Supervisor Accepts Consent
    # MM-Path: Supervisor → Notification → reviewRequest() → acceptConsent()
    #          → updateAssignment() → notifyStudent()
    # ─────────────────────────────────────────────────────────────────
    def test_TC4_2_supervisor_accepts_consent(self, driver):
        """
        TC-4.2: Supervisor Accepts Consent
        Precondition: A consent request has been sent to the supervisor
        Steps:
          1. Log in as supervisor
          2. Open notifications page
          3. Click Accept on the pending consent request
        Expected: Supervisor assigned, student notified, confirmation shown
        Status: PASS
        """
        # Step 1: Log in as supervisor
        success = login_as_supervisor(driver)
        assert success, "TC-4.2 FAILED: Could not log in as supervisor"

        # Step 2: Navigate to supervisor's notifications/requests page
        go_to(driver, "/supervisor/notifications")

        # Step 3: Click the Accept button
        accept_btn = wait_for_clickable(driver, By.ID, "acceptBtn")
        accept_btn.click()

        # Assertion: A confirmation/assignment confirmation should appear
        confirm_element = wait_for_element(driver, By.ID, "assignmentConfirm")

        assert confirm_element.is_displayed(), (
            "TC-4.2 FAILED: Assignment confirmation should appear after accepting"
        )
        confirm_text = confirm_element.text.lower()
        assert "confirmed" in confirm_text or "assigned" in confirm_text, (
            f"TC-4.2 FAILED: Confirmation should say 'confirmed' or 'assigned', got: '{confirm_element.text}'"
        )
        print(f"TC-4.2 PASSED: Consent accepted. Confirmation: '{confirm_element.text}'")

    # ─────────────────────────────────────────────────────────────────
    # MM-11: Supervisor Rejects Consent
    # MM-Path: Supervisor → Notification → reviewRequest() → rejectConsent()
    #          → updateStatus() → notifyStudent()
    # ─────────────────────────────────────────────────────────────────
    def test_TC4_3_supervisor_rejects_consent(self, driver):
        """
        TC-4.3: Supervisor Rejects Consent
        Precondition: A consent request has been sent to the supervisor
        Steps:
          1. Log in as supervisor
          2. Open notifications
          3. Click Reject on the consent request
        Expected: Status set to 'Rejected', student prompted to re-select
        Status: PASS

        NOTE: You may need a second pending request in test data for this test,
        since TC-4.2 already accepted one. Or run this test independently.
        """
        # Step 1: Log in as supervisor
        success = login_as_supervisor(driver)
        assert success, "TC-4.3 FAILED: Could not log in as supervisor"

        # Step 2: Go to notifications
        go_to(driver, "/supervisor/notifications")

        # Step 3: Click the Reject button
        reject_btn = wait_for_clickable(driver, By.ID, "rejectBtn")
        reject_btn.click()

        # Assertion: A rejection message or status should appear
        rejection_msg = wait_for_element(driver, By.ID, "rejectionMsg")

        assert rejection_msg.is_displayed(), (
            "TC-4.3 FAILED: Rejection confirmation should appear"
        )
        print(f"TC-4.3 PASSED: Consent rejected. Message: '{rejection_msg.text}'")