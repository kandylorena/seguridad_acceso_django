from django.contrib import admin
from django.contrib.auth.models import User, Group
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Perfiles'


class UserAdmin(admin.ModelAdmin):
    inlines = [UserProfileInline]
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff']
    list_filter = ['groups', 'is_staff', 'is_superuser']


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


class GroupAdmin(admin.ModelAdmin):
    list_display = ['name']
    filter_horizontal = ['permissions']


admin.site.unregister(Group)
admin.site.register(Group, GroupAdmin)
