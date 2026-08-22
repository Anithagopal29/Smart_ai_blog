from django.urls import path

from . import views

app_name = "blog"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("", views.post_list, name="post_list"),
    path("category/<str:category>/", views.category_posts, name="category_posts"),
    path("<slug:slug>/delete/", views.post_delete, name="post_delete"),
    path("<slug:slug>/", views.post_detail, name="post_detail"),
]
