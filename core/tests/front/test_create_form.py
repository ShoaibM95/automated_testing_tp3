from django.contrib.auth.models import User
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from core.models import Form, Question


@pytest.fixture
def user(db):
    return User.objects.create_user(username="alice", password="password123")


def login_as_alice(selenium, live_server):
    selenium.get(f"{live_server.url}/accounts/login/")
    selenium.find_element(By.ID, "id_username").send_keys("alice")
    selenium.find_element(By.ID, "id_password").send_keys("password123")
    selenium.find_element(By.CSS_SELECTOR, "button[type=submit]").click()

    WebDriverWait(selenium, 5).until(EC.url_contains("/forms/create/"))


def test_user_can_create_form_with_question(selenium, live_server, user):
    login_as_alice(selenium, live_server)

    selenium.find_element(By.ID, "id_title").send_keys("My First Form")
    selenium.find_element(By.NAME, "question_label").send_keys("What is your name?")
    selenium.find_element(By.CSS_SELECTOR, "button[type=submit]").click()

    WebDriverWait(selenium, 5).until(
        lambda driver: Form.objects.filter(title="My First Form").exists()
    )

    form = Form.objects.get(title="My First Form")
    assert form is not None

    question = Question.objects.get(form=form, label="What is your name?")
    assert question.question_type == "text"


def test_user_can_create_private_form(selenium, live_server, user):
    login_as_alice(selenium, live_server)

    selenium.find_element(By.ID, "id_title").send_keys("Private Form")
    selenium.find_element(By.ID, "id_is_private").click()
    selenium.find_element(By.ID, "id_allowed_emails").send_keys("bob@example.com")
    selenium.find_element(By.NAME, "question_label").send_keys("Your email?")
    selenium.find_element(By.CSS_SELECTOR, "button[type=submit]").click()

    WebDriverWait(selenium, 5).until(
        lambda driver: Form.objects.filter(title="Private Form").exists()
    )

    form = Form.objects.get(title="Private Form")
    assert form.is_private is True
    assert form.allowed_emails == "bob@example.com"

    question = Question.objects.get(form=form, label="Your email?")
    assert question.question_type == "text"