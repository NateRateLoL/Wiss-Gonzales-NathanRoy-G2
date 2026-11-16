
from django.db import models


class Router(models.Model):

    name = models.CharField(max_length=100)

    location = models.CharField(max_length=150)

    max_capacity = models.PositiveIntegerField(default=30)

    connected_users = models.PositiveIntegerField(default=0)

    is_available = models.BooleanField(default=True)

    @property
    def status(self):
        if not self.is_available:
            return "Unavailable"

        if self.connected_users >= self.max_capacity:
            return "Full"

        return "Active"

    def __str__(self):
        return self.name
