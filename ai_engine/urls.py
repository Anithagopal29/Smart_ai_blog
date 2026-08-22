from django.urls import path

from . import views

app_name = "ai_engine"

urlpatterns = [
    path("generate/", views.generate_view, name="generate"),
    path("refine/", views.refine_view, name="refine"),
]
