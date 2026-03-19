from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.auth import get_user_model

from core.models import Form, Question, FormResponse, Answer


def add_public_submission_case(owner):
    form = Form.objects.create(
        title="E2E Submit Form",
        slug="e2e-submit-form",
        owner=owner,
        is_active=True,
        is_private=False,
        allowed_emails="",
    )

    Question.objects.create(
        form=form,
        label="What is your name?",
        question_type="text",
        is_required=True,
        order=1,
    )
    Question.objects.create(
        form=form,
        label="What is your email?",
        question_type="email",
        is_required=True,
        order=2,
    )
    Question.objects.create(
        form=form,
        label="What is your phone number?",
        question_type="tel",
        is_required=False,
        order=3,
    )


def add_private_form_case(owner):
    form = Form.objects.create(
        title="E2E Private Form",
        slug="e2e-private-form",
        owner=owner,
        is_active=True,
        is_private=True,
        allowed_emails="bob@example.com",
    )

    Question.objects.create(
        form=form,
        label="What is your secret?",
        question_type="text",
        is_required=True,
        order=1,
    )


def add_stats_case(owner):
    form = Form.objects.create(
        title="E2E Stats Form",
        slug="e2e-stats-form",
        owner=owner,
        is_active=True,
        is_private=False,
        allowed_emails="",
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


def add_seed_data(owner):
    add_public_submission_case(owner)
    add_private_form_case(owner)
    add_stats_case(owner)


class Command(BaseCommand):
    help = "Initialize test DB (flush + seed)"

    def handle(self, *args, **options):
        self.stdout.write("Empty database...")
        call_command("flush", verbosity=0, interactive=False)

        self.stdout.write("Writing test data...")
        User = get_user_model()

        owner = User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password="password123",
        )

        add_seed_data(owner)

        self.stdout.write(self.style.SUCCESS("Test database created!"))