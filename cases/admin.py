from django.contrib import admin


from .models import Case

@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ("id", "drug_name", "status", "created_by", "assigned_board_member")
    list_filter = ("status",)
    search_fields = ("drug_name", "adverse_effect")
