
from django.urls import path
from . import views

urlpatterns = [
    path('', views.router_dashboard, name='router_dashboard'),
]
