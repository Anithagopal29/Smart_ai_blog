from django.conf import settings
from django.db import models


class AIGenerationLog(models.Model):
    """Tracks every AI generation request for auditing and cost monitoring."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ai_logs",
    )
    prompt = models.TextField()
    model_used = models.CharField(max_length=120)
    tokens_used = models.PositiveIntegerField(default=0)
    response_preview = models.TextField(
        blank=True,
        help_text="First 500 chars of the AI response.",
    )
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "AI Generation Log"
        verbose_name_plural = "AI Generation Logs"

    def __str__(self):
        return f"[{self.model_used}] {self.prompt[:60]}…"
