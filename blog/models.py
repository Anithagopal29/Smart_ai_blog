import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Blog(models.Model):
    """AI-generated (or manual) blog post."""

    CATEGORY_CHOICES = [
        ("technology", "Technology"),
        ("health", "Health & Wellness"),
        ("business", "Business"),
        ("finance", "Finance"),
        ("travel", "Travel"),
        ("food", "Food & Cooking"),
        ("lifestyle", "Lifestyle"),
        ("education", "Education"),
        ("science", "Science"),
        ("sports", "Sports"),
        ("entertainment", "Entertainment"),
        ("other", "Other"),
    ]

    TONE_CHOICES = [
        ("professional", "Professional"),
        ("casual", "Casual"),
        ("informative", "Informative"),
        ("persuasive", "Persuasive"),
        ("friendly", "Friendly"),
        ("formal", "Formal"),
    ]

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
    ]

    # Ownership
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blogs",
    )

    # Content
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=300, unique=True, blank=True)
    content = models.TextField(blank=True)
    excerpt = models.TextField(max_length=500, blank=True)

    # Taxonomy & tone
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="other")
    tone = models.CharField(max_length=50, choices=TONE_CHOICES, default="professional")
    keywords = models.TextField(blank=True, help_text="Comma-separated keywords")
    language = models.CharField(max_length=50, default="English")

    # Status
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="draft")

    # AI metadata
    is_ai_generated = models.BooleanField(default=True)
    ai_prompt = models.TextField(blank=True)
    ai_model = models.CharField(max_length=120, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Blog Post"
        verbose_name_plural = "Blog Posts"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or str(uuid.uuid4())[:8]
            slug = base
            n = 1
            while Blog.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        if not self.excerpt and self.content:
            self.excerpt = self.content[:300]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("blog:post_detail", kwargs={"slug": self.slug})

    def get_keywords_list(self):
        """Return keywords as a list for template iteration."""
        if self.keywords:
            return [k.strip() for k in self.keywords.split(",") if k.strip()]
        return []
