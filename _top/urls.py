"""
"""

from django.urls import path, include
from django.conf import settings

from . import views

urlpatterns = [
    path("", views.HomePageView.as_view(), name="homepage"),
    path("accounts/", include("django_registration.backends.activation.urls")),
    path("accounts/", include("django.contrib.auth.urls")),
]

if settings.DEBUG is True:
    urlpatterns.append(path("__reload__/", include("django_browser_reload.urls")))
