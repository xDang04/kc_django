from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", views.login, name="login"),
    path("callback/", views.callback, name="callback"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.list_users, name="list_users"),
    path("users/<str:user_id>/edit/", views.edit_user, name="edit_user"),
    path("users/<str:user_id>/delete/", views.delete_user_view, name="delete_user"),
]
