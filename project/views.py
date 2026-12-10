# File: project/views.py
# Author: Tiffany Yam (tiffyam@bu.edu), 12/3/26
# Description: Contains views for the project app

from django.shortcuts import render, redirect
from django.views import View
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView, TemplateView, FormView
from .models import *
from .forms import *
from django.urls import reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.utils import timezone

# Create your views here.

class CustomLoginRequiredMixin(LoginRequiredMixin):
    """A custom LoginRequiredMixin class to get the current profile."""

    def get_profile(self, request):
        """Return the current User's Profile."""

        if request.user.is_authenticated:
            user = request.user
            current_profile = Profile.objects.filter(user=user).first()
            return current_profile
        else:
            return None
            
    def get_login_url(self):
        """Return the URL for the login page."""
        return reverse("login")

    def get_friend_groups(self):
        """Return all FriendGroups the current Profile is in."""

        current_profile = self.get_profile(self.request)
        memberships = FriendGroupMember.objects.filter(profile=current_profile)
        friend_groups = FriendGroup.objects.filter(friendgroupmember__in=memberships).distinct()

        return friend_groups

    def get_friend_group(self, pk):
        """Get the currently selected FriendGroup."""

        friend_group = self.get_friend_groups().filter(pk=pk).first()
        if friend_group is None:
            return None
        
        return friend_group

    def get_context_data(self, **kwargs):
        """Return the context dictionary for use in the template."""

        context = super().get_context_data(**kwargs)
        current_profile = self.get_profile(self.request)

        memberships = FriendGroupMember.objects.filter(profile=current_profile).order_by("-join_date")

        context["current_profile"] = current_profile
        context["memberships"] = memberships

        return context
        

class HomePageView(CustomLoginRequiredMixin, TemplateView):
    """Display the home page for a user."""

    template_name = "project/home.html"


class FeedView(CustomLoginRequiredMixin, TemplateView):
    """Display the feed for a FriendGroup."""

    model = FriendGroup
    template_name = "project/feed.html"

    def get_context_data(self, **kwargs):
        """Return the context dictionary for use in the template."""

        context = super().get_context_data(**kwargs)

        current_friend_group = self.get_friend_group(self.kwargs["pk"])
        context["current_friend_group"] = current_friend_group
        context["members"] = FriendGroupMember.objects.filter(friend_group=current_friend_group).order_by("join_date")

        creation_day = current_friend_group.creation_date
        current_day_number = max((timezone.localdate() - creation_day).days + 1, 0)
        context["current_day_number"] = current_day_number
        context["tomorrow_day_number"] = current_day_number + 1

        questions = current_friend_group.get_unlocked_questions().order_by("-day_number")

        paginator = Paginator(questions, 3)
        page_obj = paginator.get_page(self.request.GET.get("page", 1))

        start = (page_obj.number - 1) * 3
        start = min(start, max(paginator.count - 3, 0))

        context["questions"] = list(reversed(questions[start:start + 3]))
        context["page_obj"] = page_obj
        
        return context


class ProfileDetailView(CustomLoginRequiredMixin, DetailView):
    """Display a Profile."""

    model = Profile
    template_name = "project/show_profile.html"
    context_object_name = "profile"

    def get_context_data(self, **kwargs):
        """Return the context dictionary for use in the template."""

        context = super().get_context_data(**kwargs)

        context["show_common_groups"] = self.object.user_id != self.request.user.pk
        context["common_friend_groups"] = FriendGroup.objects.none()
        if context["show_common_groups"]:
            context["common_friend_groups"] = self.get_friend_groups().filter(friendgroupmember__profile=self.object).distinct().order_by("name", "pk")

        return context


class FriendGroupDetailView(CustomLoginRequiredMixin, DetailView):
    """Display a FriendGroup, including its members."""

    model = FriendGroup
    template_name = "project/show_friend_group.html"
    context_object_name = "friend_group"

    def get_queryset(self):
        """Return the QuerySet of FriendGroups this Profile is in."""
        return self.get_friend_groups()

    def get_context_data(self, **kwargs):
        """Return the context dictionary for use in the template."""

        context = super().get_context_data(**kwargs)

        current_friend_group = self.object
        context["current_friend_group"] = current_friend_group
        context["members"] = FriendGroupMember.objects.filter(friend_group=current_friend_group).order_by("join_date")
        context["is_group_creator"] = current_friend_group.created_by == context["current_profile"]

        return context


class GroupOptionsView(CustomLoginRequiredMixin, TemplateView):
    """Choose whether to create or join a FriendGroup."""

    template_name = "project/group_options.html"


class CreateFriendGroupView(CustomLoginRequiredMixin, CreateView):
    """Create a FriendGroup and add its creator as a member."""

    model = FriendGroup
    form_class = CreateFriendGroupForm
    template_name = "project/create_friend_group.html"

    def form_valid(self, form):
        profile = self.get_profile(self.request)
        form.instance.created_by = profile
        response = super().form_valid(form)
        FriendGroupMember.objects.create(friend_group=self.object, profile=profile)

        return response

    def get_success_url(self):
        return reverse("show_friend_group", kwargs={"pk": self.object.pk})


class JoinGroupView(CustomLoginRequiredMixin, FormView):
    """View to join a FriendGroup."""

    form_class = JoinGroupForm
    template_name = "project/join_group.html"

    def form_valid(self, form):
        """Create a new FriendGroupMember associated with this Profile and the FriendGroup."""

        invite_code = self.request.POST.get("invite_code")
        friend_group = FriendGroup.objects.get(invite_code=invite_code)
        if friend_group is None:
            form.add_error("invite_code", "Invalid invite code.")
            return self.form_invalid(form)

        # Create a new FriendGroupMember and add 1 to the count of members.
        profile = self.get_profile(self.request)
        FriendGroupMember.objects.create(friend_group=friend_group, profile=profile)
        FriendGroup.objects.filter(pk=friend_group.pk).update(num_members=FriendGroupMember.objects.filter(friend_group=friend_group).count())
        
        return redirect("feed", pk=friend_group.pk)


class KickGroupMemberView(CustomLoginRequiredMixin, View):
    """View to allow the group creator to remove another member."""

    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        """Handle the request to kick a member."""

        friend_group = FriendGroup.objects.get(pk=self.kwargs["group_pk"])
        member = FriendGroupMember.objects.get(pk=self.kwargs["pk"], friend_group=friend_group)
        member.delete()
        FriendGroup.objects.filter(pk=friend_group.pk).update(num_members=FriendGroupMember.objects.filter(friend_group=friend_group).count())
        
        return redirect("show_friend_group", pk=friend_group.pk)


class QuestionDetailView(CustomLoginRequiredMixin, DetailView):
    """Display a Question and its Answers."""

    model = Question
    template_name = "project/question.html"
    context_object_name = "question"

    def get_context_data(self, **kwargs):
        """Return the context dictionary for use in the template."""

        context = super().get_context_data(**kwargs)

        question = self.object
        current_friend_group = self.get_friend_group(self.kwargs["group_pk"])
        context["current_friend_group"] = current_friend_group
        context["members"] = FriendGroupMember.objects.filter(friend_group=current_friend_group).order_by("join_date")
        
        answers = Answer.objects.filter(question=question)
        answers = answers.filter(friend_group_member__friend_group=current_friend_group)
        context["answers"] = answers

        context["form"] = CreateAnswerForm()

        return context

    def post(self, request, *args, **kwargs):
        """Send a POST request to create a new Answer."""

        self.object = self.get_object()
        question = self.object

        friend_group = self.get_friend_group(self.kwargs["group_pk"])
        friend_group_member = FriendGroupMember.objects.get(profile=self.get_profile(request), friend_group=friend_group)

        form = CreateAnswerForm(request.POST)

        if form.is_valid():
            answer = form.save(commit=False)
            answer.question = question
            answer.friend_group_member = friend_group_member
            answer.save()

            return redirect("question", group_pk=self.kwargs["group_pk"], pk=question.pk)

    def get_queryset(self):
        """Get the QuerySet of unlocked Questions for a FriendGroup."""

        current_friend_group = self.get_friend_group(self.kwargs["group_pk"])

        return current_friend_group.get_unlocked_questions()


class AnswerAuthorMixin(CustomLoginRequiredMixin):
    """Only allow a user to edit/delete an Answer if they are the author of that Answer."""

    model = Answer

    def get_context_data(self, **kwargs):
        """Return the context dictionary for use in the template."""

        context = super().get_context_data(**kwargs)

        current_friend_group = self.object.friend_group_member.friend_group

        context["current_friend_group"] = current_friend_group
        context["members"] = FriendGroupMember.objects.filter(friend_group=current_friend_group).order_by("join_date")

        return context

    def get_queryset(self):
        """Get the QuerySet of answers by the current user."""

        answers = super().get_queryset()
        answers = answers.filter(friend_group_member__profile=self.get_profile(self.request))
        return answers

    def get_success_url(self):
        """Return to the answer's question after editing or deleting."""

        question = self.object.question
        current_friend_group = self.object.friend_group_member.friend_group

        return reverse("question", kwargs={"group_pk": current_friend_group.pk, "pk": question.pk})


class UpdateAnswerView(AnswerAuthorMixin, UpdateView):
    """Edit an Answer."""

    model = Answer
    form_class = UpdateAnswerForm
    template_name = "project/update_answer.html"


class DeleteAnswerView(AnswerAuthorMixin, DeleteView):
    """Delete an Answer."""

    model = Answer
    template_name = "project/delete_answer.html"
