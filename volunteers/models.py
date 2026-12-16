from django.db import models
from django.contrib.auth.models import User


class VolunteerProfile(models.Model):

    VOLUNTEER_TYPES = [
        ('student', 'Student'),
        ('employee', 'Employee'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    volunteer_type = models.CharField(
        max_length=20,
        choices=VOLUNTEER_TYPES
    )

    college_name = models.CharField(
        max_length=200,
        blank=True
    )

    course = models.CharField(
        max_length=100,
        blank=True
    )

    year_sem = models.CharField(
        max_length=50,
        blank=True
    )

    company_name = models.CharField(
        max_length=200,
        blank=True
    )

    def __str__(self):
        return self.user.username


class Event(models.Model):

    event_name = models.CharField(
        max_length=200
    )

    event_place = models.CharField(
        max_length=200
    )

    description = models.TextField()

    event_date = models.DateField(
        null=True,
        blank=True
    )

    is_published = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.event_name


class EventRegistration(models.Model):

    volunteer = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE
    )

    registered_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['volunteer', 'event'],
                name='unique_volunteer_event'
            )
        ]

    def __str__(self):
        return f"{self.volunteer.username} - {self.event.event_name}"