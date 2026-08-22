from django import forms

from .models import Blog


class BlogGenerateForm(forms.Form):
    """Form for the AI generation page."""

    prompt = forms.CharField(
        widget=forms.Textarea(attrs={
            "rows": 5,
            "placeholder": "e.g. Write a comprehensive beginner's guide to Docker containers…",
        }),
        max_length=2000,
    )
    model = forms.ChoiceField(
        choices=[
            ("openai/gpt-4o-mini", "GPT-4o Mini (Fast)"),
            ("openai/gpt-4o", "GPT-4o (Best)"),
            ("anthropic/claude-3.5-sonnet", "Claude 3.5 Sonnet"),
            ("meta-llama/llama-3-70b-instruct", "Llama 3 70B"),
            ("mistralai/mistral-large-latest", "Mistral Large"),
        ],
        required=True,
    )
    category = forms.ChoiceField(
        choices=[("", "Auto-detect")] + Blog.CATEGORY_CHOICES,
        required=False,
    )
    tone = forms.ChoiceField(
        choices=Blog.TONE_CHOICES,
        initial="professional",
        required=False,
    )
    language = forms.ChoiceField(
        choices=[
            ("English", "English"),
            ("Spanish", "Spanish"),
            ("French", "French"),
            ("German", "German"),
            ("Hindi", "Hindi"),
            ("Chinese", "Chinese"),
            ("Japanese", "Japanese"),
            ("Arabic", "Arabic"),
        ],
        initial="English",
        required=False,
    )
    keywords = forms.CharField(
        max_length=500,
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "e.g. docker, containers, devops"}),
    )
