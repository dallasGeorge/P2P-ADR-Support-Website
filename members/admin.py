from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Member


@admin.register(Member)
class MemberAdmin(UserAdmin):
    model = Member

    list_display = (
        "username",
        "email",
        "role",
        "specialty",
        "is_approved",
        "is_active",
        "is_staff",
        "is_superuser",
    )

    list_filter = ("role", "is_approved", "is_active", "is_staff", "is_superuser")

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Personal info",{"fields": ("first_name", "last_name", "email", "role", "specialty")},),
        ("Approval", {"fields": ("is_approved",)}),
        ("Permissions",{"fields": ("is_active","is_staff","is_superuser","groups","user_permissions",)},),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = ((None,{"classes": ("wide",),"fields": ("username","email","role","specialty","password1","password2","is_staff","is_superuser","is_active",),},),)

    
    #approve new accounts
    actions = ["approve_users"]

    @admin.action(description="Approve selected users")
    def approve_users(self, request, queryset):
        queryset.update(is_approved=True, is_active=True)
