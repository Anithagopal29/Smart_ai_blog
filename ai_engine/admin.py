from django.contrib import admin

from .models import AIGenerationLog


@admin.register(AIGenerationLog)
class AIGenerationLogAdmin(admin.ModelAdmin):
    list_display = ("user", "model_used", "tokens_used", "success", "created_at")
    list_filter = ("success", "model_used")
    search_fields = ("prompt",)
    readonly_fields = ("user", "prompt", "model_used", "tokens_used", "response_preview", "success", "error_message", "created_at")
