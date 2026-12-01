from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import TemplateView

from . import views
from .navigation import CONTACT_DETAILS

urlpatterns = [
    path("", views.home, name="home"),
    path("sections/<slug:key>/", views.section, name="section"),
    path(
        "contacts/",
        TemplateView.as_view(
            template_name="journal/contacts.html",
            extra_context={"title": "Контакты", "details": CONTACT_DETAILS},
        ),
        name="contacts",
    ),
    path("search/", views.search, name="search"),
    path("map/", views.sitemap, name="sitemap"),
    path("account/", views.account, name="account"),
    path(
        "account/login/",
        LoginView.as_view(
            template_name="journal/login.html",
        ),
        name="login",
    ),
    path("account/logout/", LogoutView.as_view(), name="logout"),
    path("account/signup/", views.signup, name="signup"),
    path(
        "account/new-visitor/", views.register_visitor, name="register_visitor"
    ),
    path(
        "account/messages/<int:pk>/", views.conversation, name="conversation"
    ),
]
