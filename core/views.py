import re

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render, redirect
from django.utils.text import slugify

from .models import Form, FormResponse, Answer, Question


EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
PHONE_RE = re.compile(r"^(?:\+\d{2})?[0-9 -]+$")


def is_valid_email(value):
    return bool(EMAIL_RE.match(value.strip()))


def is_valid_phone(value):
    return bool(PHONE_RE.match(value.strip()))


def hydrate_questions(questions, post_data=None, errors=None):
    for question in questions:
        question.submitted_value = ""
        question.error_message = ""

        if post_data:
            question.submitted_value = post_data.get(f"question_{question.id}", "")

        if errors:
            question.error_message = errors.get(question.id, "")

    return questions


@login_required
def create_form(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        is_private = request.POST.get("is_private") == "on"
        allowed_emails = request.POST.get("allowed_emails", "").strip()

        if title:
            slug = slugify(title)
            base_slug, counter = slug, 1

            while Form.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            form = Form.objects.create(
                title=title,
                slug=slug,
                owner=request.user,
                is_active=True,
                is_private=is_private,
                allowed_emails=allowed_emails,
            )

            labels = request.POST.getlist("question_label")
            types = request.POST.getlist("question_type")

            for order, (label, question_type) in enumerate(zip(labels, types)):
                label = label.strip()
                if label:
                    Question.objects.create(
                        form=form,
                        label=label,
                        question_type=question_type,
                        order=order,
                    )

            return redirect("form_detail", slug=form.slug)

    return render(request, "core/create_form.html")


def form_detail(request, slug):
    form = get_object_or_404(Form, slug=slug, is_active=True)
    questions = list(form.questions.all())

    if form.is_private:
        has_access = request.session.get(f"form_access_{form.id}", False)

        if not has_access:
            if request.method == "POST":
                access_email = request.POST.get("access_email", "").strip()

                if form.is_email_allowed(access_email):
                    request.session[f"form_access_{form.id}"] = True
                    return redirect("form_detail", slug=form.slug)

                return render(
                    request,
                    "core/form_detail.html",
                    {
                        "form": form,
                        "questions": hydrate_questions(questions),
                        "has_access": False,
                        "access_denied": True,
                    },
                )

            return render(
                request,
                "core/form_detail.html",
                {
                    "form": form,
                    "questions": hydrate_questions(questions),
                    "has_access": False,
                    "access_denied": False,
                },
            )

    if request.method == "POST":
        errors = {}
        cleaned_answers = []

        for question in questions:
            value = request.POST.get(f"question_{question.id}", "").strip()

            if question.is_required and not value:
                errors[question.id] = "Mandatory field"
            elif question.question_type == "email" and value and not is_valid_email(value):
                errors[question.id] = "Invalid email address"
            elif question.question_type == "tel" and value and not is_valid_phone(value):
                errors[question.id] = "Invalid phone number"
            else:
                cleaned_answers.append((question, value))

        if errors:
            return render(
                request,
                "core/form_detail.html",
                {
                    "form": form,
                    "questions": hydrate_questions(questions, request.POST, errors),
                    "has_access": True,
                    "access_denied": False,
                },
            )

        form_response = FormResponse.objects.create(form=form)

        for question, value in cleaned_answers:
            Answer.objects.create(
                response=form_response,
                question=question,
                value=value,
            )

        return redirect("form_success", slug=slug)

    return render(
        request,
        "core/form_detail.html",
        {
            "form": form,
            "questions": hydrate_questions(questions),
            "has_access": True,
            "access_denied": False,
        },
    )


def form_success(request, slug):
    form = get_object_or_404(Form, slug=slug)
    return render(request, "core/form_success.html", {"form": form})


@login_required
def form_stat(request, slug):
    form = get_object_or_404(Form, slug=slug, owner=request.user)
    question_stats = []

    for question in form.questions.all():
        answers = Answer.objects.filter(question=question).select_related("response")
        question_stats.append(
            {
                "question": question,
                "answers": answers,
            }
        )

    return render(
        request,
        "core/form_stat.html",
        {
            "form": form,
            "response_count": form.responses.count(),
            "question_stats": question_stats,
        },
    )