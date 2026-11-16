
from django.contrib import admin
from .models import Router

@admin.register(Router)
class RouterAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'location',
        'connected_users',
        'max_capacity',
        'status',
        'is_available'
    )

    list_filter = ('is_available',)

    search_fields = ('name', 'location')
