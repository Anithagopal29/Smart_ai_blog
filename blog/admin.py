from django.contrib import admin

from .models import Blog


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "status", "is_ai_generated", "created_at")
    list_filter = ("status", "is_ai_generated", "category", "tone")
    search_fields = ("title", "content", "keywords")
    prepopulated_fields = {"slug": ("title",)}
    raw_id_fields = ("author",)
    date_hierarchy = "created_at"
    readonly_fields = ("ai_prompt", "ai_model")
