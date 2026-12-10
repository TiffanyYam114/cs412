# File: project/admin.py
# Author: Tiffany Yam (tiffyam@bu.edu), 12/3/26
# Description: Registers models with the admin

from django.contrib import admin

# Register your models here.

from .models import *
admin.site.register(Profile)
admin.site.register(FriendGroup)
admin.site.register(FriendGroupMember)
admin.site.register(Question)
admin.site.register(Answer)