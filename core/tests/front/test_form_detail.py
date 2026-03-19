from django.contrib.auth.models import User
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from core.models import Form, Question
from core.tests.front.form_page import FormPage


@pytest.fixture
def owner(db):
    return User.objects.create_user(username="alice", password="password123")


@pytest.fixture
def required_name_form(db, owner):
    form = Form.objects.create(
        title="Test Form",
        slug="test-required-field",
        owner=owner,
        is_active=True,
    )
    Question.objects.create(
        form=form,
        label="What is your name?",
        question_type="text",
        is_required=True,
        order=1,
    )
    return form


@pytest.fixture
def email_form(db, owner):
    form = Form.objects.create(
        title="Email Form",
        slug="email-form",
        owner=owner,
        is_active=True,
    )
    Question.objects.create(
        form=form,
        label="What is your email?",
        question_type="email",
        is_required=True,
        order=1,
    )
    return form


@pytest.fixture
def phone_form(db, owner):
    form = Form.objects.create(
        title="Phone Form",
        slug="phone-form",
        owner=owner,
        is_active=True,
    )
    Question.objects.create(
        form=form,
        label="What is your phone number?",
        question_type="tel",
        is_required=False,
        order=1,
    )
    return form


@pytest.fixture
def private_form(db, owner):
    form = Form.objects.create(
        title="Private Form",
        slug="private-form",
        owner=owner,
        is_active=True,
        is_private=True,
        allowed_emails="bob@example.com, eve@example.com",
    )
    Question.objects.create(
        form=form,
        label="What is your secret?",
        question_type="text",
        is_required=True,
        order=1,
    )
    return form


def test_mandatory_field__ok(selenium, live_server, required_name_form):
    page = FormPage(selenium, live_server, required_name_form)

    page.write_in_input("What is your name?", "Alice")

    page.assert_no_error()


def test_mandatory_field__error_shown(selenium, live_server, required_name_form):
    page = FormPage(selenium, live_server, required_name_form)

    field = page.get_input("What is your name?")
    field.click()
    field.send_keys(Keys.TAB)

    page.assert_has_error("Mandatory field")


def test_email_field__error(selenium, live_server, email_form):
    page = FormPage(selenium, live_server, email_form)

    page.write_in_input("What is your email?", "bob")

    page.assert_has_error("Invalid email address")


def test_email_field__ok(selenium, live_server, email_form):
    page = FormPage(selenium, live_server, email_form)

    page.write_in_input("What is your email?", "bob@example.com")

    page.assert_no_error()


def test_phone_field__error(selenium, live_server, phone_form):
    page = FormPage(selenium, live_server, phone_form)

    page.write_in_input("What is your phone number?", "06ABCD")

    page.assert_has_error("Invalid phone number")


def test_phone_field__ok(selenium, live_server, phone_form):
    page = FormPage(selenium, live_server, phone_form)

    page.write_in_input("What is your phone number?", "+33 6 12 34 56 78")

    page.assert_no_error()


def test_private_form__ok(selenium, live_server, private_form):
    page = FormPage(selenium, live_server, private_form)

    WebDriverWait(selenium, 5).until(
        EC.presence_of_element_located((By.ID, "id_access_email"))
    )

    page.submit_access_email("bob@example.com")

    WebDriverWait(selenium, 5).until(
        EC.presence_of_element_located(
            (By.XPATH, "//label[contains(normalize-space(.), 'What is your secret?')]")
        )
    )

    assert "What is your secret?" in selenium.page_source


def test_private_form__access_denied(selenium, live_server, private_form):
    page = FormPage(selenium, live_server, private_form)

    WebDriverWait(selenium, 5).until(
        EC.presence_of_element_located((By.ID, "id_access_email"))
    )

    page.submit_access_email("mallory@example.com")

    WebDriverWait(selenium, 5).until(
        EC.text_to_be_present_in_element((By.TAG_NAME, "body"), "access denied")
    )

    assert "access denied" in selenium.page_source