from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):

    ROLE_CHOICES = [
        ('STUDENT', 'Student'),
        ('TEACHER', 'Teacher'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='STUDENT'
    )


    selected_router = models.ForeignKey(
        'routers.Router',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='selected_profiles'
    )


    def __str__(self):
        return f"{self.user.username} - {self.role}"