from django.db import models
from django.contrib.auth.models import User


class Form(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="forms",
        null=True,
        blank=True,
    )
    is_active = models.BooleanField(default=True)
    is_private = models.BooleanField(default=False)
    allowed_emails = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def allowed_email_list(self):
        return [
            email.strip().lower()
            for email in self.allowed_emails.split(",")
            if email.strip()
        ]

    def is_email_allowed(self, email):
        return email.strip().lower() in self.allowed_email_list()


class Question(models.Model):
    QUESTION_TYPES = [
        ("text", "Text"),
        ("textarea", "Textarea"),
        ("email", "Email"),
        ("tel", "Phone number"),
    ]

    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="questions")
    label = models.CharField(max_length=255)
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default="text")
    is_required = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.form.title} — {self.label}"


class FormResponse(models.Model):
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="responses")
    submitted_at = models.DateTimeField(auto_now_add=True)


class Answer(models.Model):
    response = models.ForeignKey(FormResponse, on_delete=models.CASCADE, related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    value = models.TextField(blank=True)