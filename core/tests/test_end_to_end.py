import sqlite3
from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


URL = "http://localhost:8000"
DB_PATH = Path(__file__).resolve().parents[2] / "db.sqlite3"


def get_db_connection():
    return sqlite3.connect(DB_PATH)


def login_as_alice(selenium):
    selenium.get(f"{URL}/accounts/login/")
    selenium.find_element(By.ID, "id_username").send_keys("alice")
    selenium.find_element(By.ID, "id_password").send_keys("password123")
    selenium.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
    WebDriverWait(selenium, 5).until(EC.url_contains("/forms/create/"))


def get_input_by_label(selenium, label_text):
    return selenium.find_element(
        By.XPATH,
        f"//label[contains(normalize-space(.), '{label_text}')]/following-sibling::*[1]"
    )


def test_user_can_fill_public_form_and_answers_are_saved(selenium):
    selenium.get(f"{URL}/forms/e2e-submit-form/")

    get_input_by_label(selenium, "What is your name?").send_keys("Visitor")
    get_input_by_label(selenium, "What is your email?").send_keys("visitor@example.com")
    get_input_by_label(selenium, "What is your phone number?").send_keys("+33 6 12 34 56 78")

    selenium.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
    WebDriverWait(selenium, 5).until(EC.url_contains("/success/"))

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT COUNT(*)
        FROM core_formresponse fr
        JOIN core_form f ON fr.form_id = f.id
        WHERE f.slug = ?
        """,
        ("e2e-submit-form",),
    )
    response_count = cur.fetchone()[0]

    cur.execute(
        """
        SELECT a.value
        FROM core_answer a
        JOIN core_question q ON a.question_id = q.id
        JOIN core_formresponse fr ON a.response_id = fr.id
        JOIN core_form f ON fr.form_id = f.id
        WHERE f.slug = ?
        ORDER BY q."order"
        """,
        ("e2e-submit-form",),
    )
    answer_values = [row[0] for row in cur.fetchall()]

    conn.close()

    assert response_count >= 1
    assert "Visitor" in answer_values
    assert "visitor@example.com" in answer_values
    assert "+33 6 12 34 56 78" in answer_values


def test_creator_can_see_statistics(selenium):
    login_as_alice(selenium)

    selenium.get(f"{URL}/forms/e2e-stats-form/stats/")

    WebDriverWait(selenium, 5).until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )

    page_text = selenium.page_source

    assert "Statistics for E2E Stats Form" in page_text
    assert "Responses: 2" in page_text
    assert "Bob" in page_text
    assert "Alice" in page_text
    assert "Paris" in page_text
    assert "Lyon" in page_text


def test_user_with_allowed_email_can_access_private_form(selenium):
    selenium.get(f"{URL}/forms/e2e-private-form/")

    WebDriverWait(selenium, 5).until(
        EC.presence_of_element_located((By.ID, "id_access_email"))
    )

    selenium.find_element(By.ID, "id_access_email").send_keys("bob@example.com")
    selenium.find_element(By.CSS_SELECTOR, "button[type=submit]").click()

    WebDriverWait(selenium, 5).until(
        EC.presence_of_element_located(
            (By.XPATH, "//label[contains(normalize-space(.), 'What is your secret?')]")
        )
    )

    assert "What is your secret?" in selenium.page_source


def test_user_with_forbidden_email_is_denied_private_form(selenium):
    selenium.get(f"{URL}/forms/e2e-private-form/")

    WebDriverWait(selenium, 5).until(
        EC.presence_of_element_located((By.ID, "id_access_email"))
    )

    selenium.find_element(By.ID, "id_access_email").send_keys("mallory@example.com")
    selenium.find_element(By.CSS_SELECTOR, "button[type=submit]").click()

    WebDriverWait(selenium, 5).until(
        EC.text_to_be_present_in_element((By.TAG_NAME, "body"), "access denied")
    )

    assert "access denied" in selenium.page_source