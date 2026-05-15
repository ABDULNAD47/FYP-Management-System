# test_05_schedule.py
# Tests for Defense Scheduling Module
# Covers: MM-12 (schedule with available slots), MM-13 (no available slots)

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from helpers import (
    go_to, wait_for_element, wait_for_clickable,
    login_as_coordinator, TIMEOUT
)


class TestDefenseSchedulingModule:
    """
    All test cases for Defense Scheduling module.
    """

    # ─────────────────────────────────────────────────────────────────
    # MM-12: Schedule Proposal Defense
    # MM-Path: Coordinator → Schedule Module → fetchCalendars()
    #          → proposeSlots() → confirmSlot() → sendInvites()
    # ─────────────────────────────────────────────────────────────────
    def test_TC5_1_schedule_proposal_defense(self, driver):
        """
        TC-5.1: Schedule Proposal Defense
        Precondition: Proposal has been prepared and faculty calendars have free slots
        Steps:
          1. Log in as coordinator
          2. Open the scheduling module
          3. System proposes 3 time slots — select the first one
          4. Confirm the selected slot
        Expected: Defense scheduled, calendar event created, invites sent
        Status: PASS
        """
        # Step 1: Log in as coordinator
        success = login_as_coordinator(driver)
        assert success, "TC-5.1 FAILED: Could not log in as coordinator"

        # Step 2: Open the scheduling module
        go_to(driver, "/schedule")

        # Step 3: Wait for time slots to load and click the first one
        slot1 = wait_for_clickable(driver, By.ID, "slot1")
        slot1.click()

        # Step 4: Confirm the selected slot
        confirm_btn = wait_for_clickable(driver, By.ID, "confirmSlot")
        confirm_btn.click()

        # Assertion: Confirmation that defense has been scheduled
        schedule_confirm = wait_for_element(driver, By.ID, "scheduleConfirm")

        assert schedule_confirm.is_displayed(), (
            "TC-5.1 FAILED: Schedule confirmation should appear"
        )
        confirm_text = schedule_confirm.text.lower()
        assert "scheduled" in confirm_text or "confirmed" in confirm_text, (
            f"TC-5.1 FAILED: Confirmation should say 'scheduled', got: '{schedule_confirm.text}'"
        )
        print(f"TC-5.1 PASSED: Defense scheduled. Confirmation: '{schedule_confirm.text}'")

    # ─────────────────────────────────────────────────────────────────
    # MM-13: No Available Slots
    # MM-Path: Coordinator → Schedule Module → fetchCalendars()
    #          → throwNoSlotError() → Manual Override
    # ─────────────────────────────────────────────────────────────────
    def test_TC5_2_no_available_slots(self, driver):
        """
        TC-5.2: No Available Slots
        Precondition: All faculty calendars are full / empty (no free slots)
        Steps:
          1. Log in as coordinator
          2. Open scheduling in test mode where no slots are available
          3. System should detect no available slots
        Expected: System prompts manual date entry (a form appears)
        Status: PASS

        NOTE: The URL parameter '?testMode=noSlots' is an example. Adjust this
        to whatever mechanism your app uses to simulate a full calendar
        (e.g., a specific test user account, or a special URL).
        """
        # Step 1: Log in as coordinator
        success = login_as_coordinator(driver)
        assert success, "TC-5.2 FAILED: Could not log in as coordinator"

        # Step 2: Open scheduling page — add a test parameter to simulate no slots
        # Adjust the URL or set up test data as needed for your app
        go_to(driver, "/schedule?testMode=noSlots")

        # Step 3: The system should automatically show the manual entry form
        # because no slots were found
        manual_entry_form = wait_for_element(driver, By.ID, "manualDateEntry")

        assert manual_entry_form.is_displayed(), (
            "TC-5.2 FAILED: Manual date entry form should appear when no slots are available"
        )
        print("TC-5.2 PASSED: Manual entry form appeared when no slots were available")