# File: project/urls.py
# Author: Tiffany Yam (tiffyam@bu.edu), 12/3/26
# Description: Contains URLs specific to the project app

from django.urls import path, reverse_lazy
from .views import *
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("", HomePageView.as_view(), name="home"),
    path("home", HomePageView.as_view(), name="home"),
    path("feed/<int:pk>", FeedView.as_view(), name="feed"),
    path("profile/<int:pk>", ProfileDetailView.as_view(), name="show_profile"),
    path("friend_group/<int:pk>", FriendGroupDetailView.as_view(), name="show_friend_group"),
    path("groups/", GroupOptionsView.as_view(), name="group_options"),
    path("groups/create/", CreateFriendGroupView.as_view(), name="create_friend_group"),
    path("groups/join/", JoinGroupView.as_view(), name="join_group"),
    path("friend_group/<int:group_pk>/members/<int:pk>/kick/", KickGroupMemberView.as_view(), name="kick_group_member"),
    path("friend_group/<int:group_pk>/question/<int:pk>", QuestionDetailView.as_view(), name="question"),
    path("answer/<int:pk>/edit/", UpdateAnswerView.as_view(), name="update_answer"),
    path("answer/<int:pk>/delete/", DeleteAnswerView.as_view(), name="delete_answer"),
    path("login/", auth_views.LoginView.as_view(template_name="project/login.html", next_page="home"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="logout_confirmation"), name="logout"),
    path("logout/confirm", TemplateView.as_view(template_name="project/logged_out.html"), name="logout_confirmation"),
]
