# test_02_group.py
# Tests for Group Formation Module
# Covers: MM-4 (valid group creation), MM-5 (duplicate member error)

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from helpers import (
    go_to, wait_for_element, wait_for_clickable,
    login_as_admin, TIMEOUT
)


class TestGroupFormationModule:
    """
    All test cases for Group Formation module.
    """

    # ─────────────────────────────────────────────────────────────────
    # STC-02 / MM-4: Valid Group Formation
    # MM-Path: Student → Group Form → submitGroup() → validateMembers()
    #          → saveGroup() → Confirmation
    # ─────────────────────────────────────────────────────────────────
    def test_TC2_1_valid_group_formation(self, driver):
        """
        TC-2.1: Valid Group Formation
        Precondition: At least 2 students are logged in / available
        Steps:
          1. Log in as student/admin
          2. Navigate to Group Creation page
          3. Fill in group name
          4. Add a member student ID
          5. Click Submit
        Expected: Group created, success confirmation shown
        Status: PASS
        """
        # Step 1: Log in first
        success = login_as_admin(driver)
        assert success, "TC-2.1 FAILED: Could not log in before running group test"

        # Step 2: Navigate to group creation page
        go_to(driver, "/group/create")

        # Step 3: Fill in the group name
        group_name_field = wait_for_element(driver, By.ID, "groupName")
        group_name_field.clear()
        group_name_field.send_keys("Team Alpha")

        # Step 4: Add a member ID
        member_field = wait_for_element(driver, By.ID, "member1")
        member_field.clear()
        member_field.send_keys("s001")

        # Step 5: Submit the group form
        submit_btn = wait_for_clickable(driver, By.ID, "submitGroup")
        submit_btn.click()

        # Assertion: Success message should appear
        success_msg = wait_for_element(driver, By.ID, "successMsg")

        assert success_msg.is_displayed(), (
            "TC-2.1 FAILED: Success message should be displayed after group creation"
        )
        print(f"TC-2.1 PASSED: Group created. Message: '{success_msg.text}'")

    # ─────────────────────────────────────────────────────────────────
    # MM-5: Duplicate Group Member
    # MM-Path: Student → Group Form → submitGroup() → validateMembers()
    #          → throwDuplicateError() → Error
    # ─────────────────────────────────────────────────────────────────
    def test_TC2_2_duplicate_group_member(self, driver):
        """
        TC-2.2: Duplicate Group Member
        Precondition: Student s001 is already assigned to another group
        Steps:
          1. Log in
          2. Go to group creation
          3. Add student ID that is already in a group (s001)
          4. Submit
        Expected: Error 'Student already assigned' displayed
        Status: PASS

        NOTE: This test assumes s001 was assigned in TC-2.1. If tests run independently,
        set up your test data so s001 is already in a group beforehand.
        """
        # Step 1: Log in
        success = login_as_admin(driver)
        assert success, "TC-2.2 FAILED: Could not log in"

        # Step 2: Go to group creation page
        go_to(driver, "/group/create")

        # Step 3: Try to add the SAME member who is already in a group
        group_name_field = wait_for_element(driver, By.ID, "groupName")
        group_name_field.clear()
        group_name_field.send_keys("Team Beta")

        member_field = wait_for_element(driver, By.ID, "member1")
        member_field.clear()
        member_field.send_keys("s001")   # s001 is already in Team Alpha

        # Step 4: Click submit
        submit_btn = wait_for_clickable(driver, By.ID, "submitGroup")
        submit_btn.click()

        # Assertion: Duplicate error message should appear
        # IMPORTANT: Update "duplicateError" with your app's actual error element ID
        error_msg = wait_for_element(driver, By.ID, "duplicateError")

        assert error_msg.is_displayed(), (
            "TC-2.2 FAILED: Duplicate member error should be displayed"
        )
        assert "already" in error_msg.text.lower(), (
            f"TC-2.2 FAILED: Error should say 'already assigned', got: '{error_msg.text}'"
        )
        print(f"TC-2.2 PASSED: Duplicate error shown: '{error_msg.text}'")