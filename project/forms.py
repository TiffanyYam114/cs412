# File: project/forms.py
# Author: Tiffany Yam (tiffyam@bu.edu), 12/8/26
# Description: Forms for the project app.

from django import forms
from .models import *


class CreateAnswerForm(forms.ModelForm):
    """A form to add an Answer."""

    class Meta:
        """Relate this form to the Answer model."""

        model = Answer
        fields = ["text"]
        labels = {"text": ""}
        widgets = {"text": forms.Textarea(attrs={"rows": 3})}


class UpdateAnswerForm(forms.ModelForm):
    """A form to update an Answer."""

    class Meta:
        """Relate this form to the Answer model."""

        model = Answer
        fields = ["text"]
        labels = {"text": ""}
        widgets = {"text": forms.Textarea(attrs={"rows": 3})}


class CreateFriendGroupForm(forms.ModelForm):
    """A form to create a FriendGroup."""

    class Meta:
        model = FriendGroup
        fields = ["name", "group_image", "description"]
        labels = {"name": "Group name", "group_image": "Group image"}
        widgets = {
            "name": forms.TextInput(),
            "group_image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }


class JoinGroupForm(forms.Form):
    """A form to enter an invite code to join a FriendGroup."""

    invite_code = forms.RegexField(
        regex=r"^[A-Za-z0-9]{8}$", min_length=8, max_length=8, strip=True,
        label="Invite code", 
        widget=forms.TextInput(attrs={"placeholder": "XXXXXXXX", "autocapitalize": "characters"}))
