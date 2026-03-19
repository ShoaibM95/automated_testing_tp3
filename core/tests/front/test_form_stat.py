from django.contrib.auth.models import User
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from core.models import Form, Question, FormResponse, Answer


@pytest.fixture
def owner(db):
    return User.objects.create_user(username="alice", password="password123")


@pytest.fixture
def form_with_stats(db, owner):
    form = Form.objects.create(
        title="Stats Form",
        slug="stats-form",
        owner=owner,
        is_active=True,
    )

    question_name = Question.objects.create(
        form=form,
        label="What is your name?",
        question_type="text",
        is_required=True,
        order=1,
    )
    question_city = Question.objects.create(
        form=form,
        label="Where do you live?",
        question_type="text",
        is_required=False,
        order=2,
    )

    response_1 = FormResponse.objects.create(form=form)
    Answer.objects.create(response=response_1, question=question_name, value="Bob")
    Answer.objects.create(response=response_1, question=question_city, value="Paris")

    response_2 = FormResponse.objects.create(form=form)
    Answer.objects.create(response=response_2, question=question_name, value="Alice")
    Answer.objects.create(response=response_2, question=question_city, value="Lyon")

    return form


def login_as_alice(selenium, live_server):
    selenium.get(f"{live_server.url}/accounts/login/")
    selenium.find_element(By.ID, "id_username").send_keys("alice")
    selenium.find_element(By.ID, "id_password").send_keys("password123")
    selenium.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
    WebDriverWait(selenium, 5).until(EC.url_contains("/forms/create/"))


def test_owner_can_see_form_statistics(selenium, live_server, form_with_stats, owner):
    login_as_alice(selenium, live_server)

    selenium.get(f"{live_server.url}/forms/{form_with_stats.slug}/stats/")

    page_text = selenium.page_source

    assert "Statistics for Stats Form" in page_text
    assert "Responses: 2" in page_text
    assert "What is your name?" in page_text
    assert "Where do you live?" in page_text
    assert "Bob" in page_text
    assert "Alice" in page_text
    assert "Paris" in page_text
    assert "Lyon" in page_text