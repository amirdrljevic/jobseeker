# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower


class User(AbstractUser):
    """
    Custom user model.
    - Keeps username for login.
    - Makes email required & unique (case-insensitive).
    - Adds a persona role: SEEKER / COMPANY.
    """

    class Roles(models.TextChoices):
        SEEKER = "SEEKER", "Job Seeker"
        COMPANY = "COMPANY", "Company"

    # Override the default field to enforce uniqueness at the ORM level
    email = models.EmailField("email address", unique=True)

    role = models.CharField(
        max_length=20,
        choices=Roles.choices,
        default=Roles.SEEKER,
        help_text="Select user role",
    )

    class Meta:
        constraints = [
            # DB-level case-insensitive unique email (PostgreSQL functional index)
            models.UniqueConstraint(
                Lower("email"),
                name="accounts_user_email_ci_uniq",
            ),
        ]

    def save(self, *args, **kwargs):
        # Normalize emails to lowercase & trimmed
        if self.email:
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.username} ({self.get_role_display()})"
