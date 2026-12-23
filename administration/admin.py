from django.contrib import admin
from .models import AdminActionLog, SupportTicket, SuspensionAppeal


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("subject", "user", "status", "created_at", "handled_by")
    list_filter = ("status", "created_at")
    search_fields = ("subject", "details", "user__username")


@admin.register(SuspensionAppeal)
class SuspensionAppealAdmin(admin.ModelAdmin):
    list_display = ("user", "status", "created_at", "reviewed_by")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "message")


@admin.register(AdminActionLog)
class AdminActionLogAdmin(admin.ModelAdmin):
    list_display = ("admin", "action_type", "target_type", "target_label", "created_at")
    list_filter = ("action_type", "target_type")
    search_fields = ("target_label", "reason", "admin__username")
