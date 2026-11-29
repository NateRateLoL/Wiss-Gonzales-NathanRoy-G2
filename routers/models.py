from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.db.models import F, Q


class Router(models.Model):

    name = models.CharField(
        max_length=100,
        blank=False
    )

    location = models.CharField(
        max_length=150,
        blank=False
    )

    max_capacity = models.PositiveIntegerField(
        default=30,
        validators=[MinValueValidator(1)]
    )

    connected_users = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )

    is_available = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(max_capacity__gte=1),
                name='router_capacity_at_least_one'
            ),
            models.CheckConstraint(
                condition=Q(connected_users__lte=F('max_capacity')),
                name='router_users_within_capacity'
            ),
        ]

    def clean(self):
        super().clean()

        if not self.name or not self.name.strip():
            raise ValidationError({
                'name': 'Router name cannot be empty.'
            })

        if not self.location or not self.location.strip():
            raise ValidationError({
                'location': 'Router location cannot be empty.'
            })

        if self.max_capacity < 1:
            raise ValidationError({
                'max_capacity': 'Maximum capacity must be at least 1.'
            })

        if self.connected_users > self.max_capacity:
            raise ValidationError({
                'connected_users': 'Connected users cannot exceed maximum capacity.'
            })

    @property
    def status(self):
        if not self.is_available:
            return "Unavailable"

        if self.connected_users >= self.max_capacity:
            return "Full"

        return "Active"

    def __str__(self):
        return self.name
