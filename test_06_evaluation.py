# test_06_evaluation.py
# Tests for Evaluation & Result Compilation Module
# Covers: MM-14 (final evaluation submission), MM-15 (score anomaly detection)

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from helpers import (
    go_to, wait_for_element, wait_for_clickable,
    login_as_examiner, login_as_coordinator, TIMEOUT
)


class TestEvaluationModule:
    """
    All test cases for Evaluation & Result Compilation module.
    """

    # ─────────────────────────────────────────────────────────────────
    # MM-14: Final Evaluation Submission
    # MM-Path: Examiner → Digital Rubric → fillScores() → validateScores()
    #          → calculateFinal() → submitResult()
    # ─────────────────────────────────────────────────────────────────
    def test_TC6_1_final_evaluation_submission(self, driver):
        """
        TC-6.1: Final Evaluation Submission
        Precondition: Final defense has been conducted
        Steps:
          1. Log in as examiner
          2. Open the digital rubric/evaluation form
          3. Fill in score values for each criterion
          4. Submit the evaluation
        Expected: Scores saved, final grade auto-calculated and displayed
        Status: PASS
        """
        # Step 1: Log in as examiner
        success = login_as_examiner(driver)
        assert success, "TC-6.1 FAILED: Could not log in as examiner"

        # Step 2: Open the evaluation rubric page
        go_to(driver, "/evaluation/rubric")

        # Step 3: Fill in scores for each rubric criterion
        # Adjust field IDs to match your app's actual rubric form fields
        score1 = wait_for_element(driver, By.ID, "score1")
        score1.clear()
        score1.send_keys("85")

        score2 = driver.find_element(By.ID, "score2")
        score2.clear()
        score2.send_keys("90")

        score3 = driver.find_element(By.ID, "score3")
        score3.clear()
        score3.send_keys("78")

        # Step 4: Submit the completed rubric
        submit_btn = wait_for_clickable(driver, By.ID, "submitRubric")
        submit_btn.click()

        # Assertion: Final grade element should appear with a computed value
        final_grade = wait_for_element(driver, By.ID, "finalGrade")

        assert final_grade.is_displayed(), (
            "TC-6.1 FAILED: Final grade element should be visible after submission"
        )
        assert final_grade.text.strip() != "", (
            "TC-6.1 FAILED: Final grade should not be empty — should be auto-calculated"
        )
        print(f"TC-6.1 PASSED: Evaluation submitted. Calculated grade: '{final_grade.text}'")

    # ─────────────────────────────────────────────────────────────────
    # MM-15: Score Anomaly Detection
    # MM-Path: System → Anomaly Detector → compareScores()
    #          → flagDiscrepancy() → alertCoordinator()
    # ─────────────────────────────────────────────────────────────────
    def test_TC6_2_score_anomaly_detection(self, driver):
        """
        TC-6.2: Score Anomaly Detection
        Precondition: Two examiners have submitted scores that are more than 10% apart
        Steps:
          1. Log in as coordinator
          2. Navigate to the alerts/anomaly detection section
        Expected: Coordinator sees a flagged alert for the score discrepancy
        Status: PASS

        NOTE: This test assumes the test data already has two examiner scores
        entered with >10% difference (e.g., 80 and 55). Set this up in your
        test database or test fixtures before running.
        """
        # Step 1: Log in as coordinator (they receive the anomaly alerts)
        success = login_as_coordinator(driver)
        assert success, "TC-6.2 FAILED: Could not log in as coordinator"

        # Step 2: Go to the coordinator's alerts/notifications page
        go_to(driver, "/coordinator/alerts")

        # Assertion: An anomaly alert element should be visible
        anomaly_alert = wait_for_element(driver, By.ID, "anomalyAlert")

        assert anomaly_alert.is_displayed(), (
            "TC-6.2 FAILED: Anomaly alert should be visible to coordinator"
        )
        alert_text = anomaly_alert.text.lower()
        assert ("discrepancy" in alert_text or
                "score" in alert_text or
                "anomaly" in alert_text or
                "flag" in alert_text), (
            f"TC-6.2 FAILED: Alert text should reference discrepancy, got: '{anomaly_alert.text}'"
        )
        print(f"TC-6.2 PASSED: Anomaly alert shown: '{anomaly_alert.text}'")