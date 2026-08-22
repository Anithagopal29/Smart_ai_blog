import logging
import time

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from blog.forms import BlogGenerateForm
from blog.models import Blog

from .client import generate_post
from .models import AIGenerationLog

logger = logging.getLogger(__name__)


@login_required
def generate_view(request):
    """Show the generation form; on POST call OpenRouter and redirect to review."""
    if request.method == "POST":
        form = BlogGenerateForm(request.POST)
        if form.is_valid():
            prompt = form.cleaned_data["prompt"]
            model = form.cleaned_data["model"]
            category = form.cleaned_data.get("category") or "other"
            tone = form.cleaned_data.get("tone") or "professional"
            language = form.cleaned_data.get("language") or "English"
            keywords = form.cleaned_data.get("keywords", "")

            start = time.time()

            try:
                result = generate_post(prompt, model=model)
                elapsed = round(time.time() - start, 1)

                # Log generation
                AIGenerationLog.objects.create(
                    user=request.user,
                    prompt=prompt,
                    model_used=result.get("model_used", model),
                    tokens_used=result.get("tokens_used", 0),
                    response_preview=result.get("content", "")[:500],
                    success=True,
                )

                # Merge AI-generated keywords with user-provided ones
                ai_tags = result.get("tags", [])
                all_keywords = keywords
                if ai_tags:
                    if all_keywords:
                        all_keywords += ", "
                    all_keywords += ", ".join(ai_tags)

                # Store in session for the review page
                request.session["generated_blog"] = {
                    "title": result.get("title", "Untitled"),
                    "content": result.get("content", ""),
                    "excerpt": result.get("excerpt", ""),
                    "keywords": all_keywords,
                    "prompt": prompt,
                    "model": model,
                    "tokens_used": result.get("tokens_used", 0),
                    "gen_time": f"{elapsed}s",
                    "category": category,
                    "tone": tone,
                    "language": language,
                }

                return redirect("ai_engine:refine")

            except RuntimeError as exc:
                # Log failure
                AIGenerationLog.objects.create(
                    user=request.user,
                    prompt=prompt,
                    model_used=model,
                    success=False,
                    error_message=str(exc),
                )
                messages.error(request, f"AI generation failed: {exc}")
    else:
        form = BlogGenerateForm()

    return render(request, "ai_engine/generate.html", {
        "form": form,
        "categories": Blog.CATEGORY_CHOICES,
    })


@login_required
def refine_view(request):
    """Review / edit generated content, then save as draft or publish."""
    generated = request.session.get("generated_blog")

    if request.method == "POST":
        # Save to database
        title = request.POST.get("title", "Untitled")
        content = request.POST.get("content", "")
        excerpt = request.POST.get("excerpt", "")
        status = request.POST.get("status", "draft")
        keywords = request.POST.get("keywords", "")

        blog = Blog.objects.create(
            author=request.user,
            title=title,
            content=content,
            excerpt=excerpt,
            status=status,
            is_ai_generated=True,
            ai_prompt=generated.get("prompt", "") if generated else "",
            ai_model=generated.get("model", "") if generated else "",
            category=generated.get("category", "other") if generated else "other",
            tone=generated.get("tone", "professional") if generated else "professional",
            keywords=keywords or (generated.get("keywords", "") if generated else ""),
            language=generated.get("language", "English") if generated else "English",
        )

        # Clear session
        request.session.pop("generated_blog", None)

        action = "published" if status == "published" else "saved as draft"
        messages.success(request, f'"{blog.title}" has been {action}!')
        return redirect("blog:post_detail", slug=blog.slug)

    # GET — show review page
    if not generated:
        messages.warning(request, "No generated content found. Please generate a blog first.")
        return redirect("ai_engine:generate")

    return render(request, "ai_engine/refine.html", {
        "generated_title": generated.get("title", ""),
        "generated_content": generated.get("content", ""),
        "generated_excerpt": generated.get("excerpt", ""),
        "generated_keywords": generated.get("keywords", ""),
        "model_used": generated.get("model", ""),
        "tokens_used": generated.get("tokens_used", 0),
        "gen_time": generated.get("gen_time", ""),
    })
