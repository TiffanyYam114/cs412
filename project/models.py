# File: project/models.py
# Author: Tiffany Yam (tiffyam@bu.edu), 12/1/26
# Description: Contains models for the project app.

from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User

# For generating an invite code
import random
import string

# For question unlocks
from django.utils import timezone

# Create your models here.

def generate_invite_code():
    characters = string.ascii_uppercase + string.digits
    code = "".join(random.choices(characters, k=8))
    return code


class Profile(models.Model):
    """Models the data of a user profile."""

    username = models.TextField(blank=False)
    display_name = models.TextField(blank=False)
    profile_image = models.ImageField(blank=False)
    bio_text = models.TextField(blank=True)
    join_date = models.DateField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="+")

    def __str__(self):
        """Return a string representation of this Profile."""
        return f"{self.display_name}"


class FriendGroup(models.Model):
    """Models the data of a friend group."""

    name = models.TextField(blank=False)
    group_image = models.ImageField(blank=False)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(Profile, on_delete=models.CASCADE)
    creation_date = models.DateField(auto_now_add=True)
    num_members = models.IntegerField(default=1)
    invite_code = models.CharField(max_length=8, default=generate_invite_code, unique=True)

    def __str__(self):
        """Return a string representation of this FriendGroup."""
        return f"{self.name}"

    def get_unlocked_questions(self):
        """Return the questions available for this FriendGroup."""

        creation_day = self.creation_date
        today = timezone.localdate()

        available_days = max((today - creation_day).days + 1, 0)

        return Question.objects.filter(day_number__lte=available_days)


class FriendGroupMember(models.Model):
    """Models the data of a member of a friend group."""

    friend_group = models.ForeignKey(FriendGroup, on_delete=models.CASCADE)
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE)
    join_date = models.DateField(auto_now_add=True)

    def __str__(self):
        """Return a string representation of this FriendGroupMember."""
        return f"{self.profile.username} is in {self.friend_group.name}"


class Question(models.Model):
    """Models the data of a daily question."""

    day_number = models.PositiveIntegerField(unique=True)
    text = models.TextField(blank=True)
    num_answers = models.IntegerField(default=0)

    def __str__(self):
        """Return a string representation of this Question."""
        return f"Day {self.day_number}: {self.text}"


class Answer(models.Model):
    """Models the data of an answer."""

    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    text = models.TextField(blank=True)
    friend_group_member = models.ForeignKey(FriendGroupMember, on_delete=models.CASCADE)
    answer_date = models.DateField(auto_now_add=True)

    def __str__(self):
        """Return a string representation of this Answer."""
        return f"Day {self.question.day_number}: {self.friend_group_member.profile.username} answered \"{self.text}\""
