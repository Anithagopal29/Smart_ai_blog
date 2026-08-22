from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Blog


@login_required
def dashboard(request):
    """Author dashboard with stats and recent posts."""
    user_blogs = Blog.objects.filter(author=request.user)
    return render(request, "blog/dashboard.html", {
        "total_posts": user_blogs.count(),
        "published_posts": user_blogs.filter(status="published").count(),
        "draft_posts": user_blogs.filter(status="draft").count(),
        "ai_posts": user_blogs.filter(is_ai_generated=True).count(),
        "recent_posts": user_blogs[:5],
    })


@login_required
def post_list(request):
    """Saved blogs — optionally filtered by category."""
    posts = Blog.objects.filter(author=request.user)
    current_category = request.GET.get("category", "")

    if current_category:
        posts = posts.filter(category=current_category)

    return render(request, "blog/post_list.html", {
        "posts": posts,
        "categories": Blog.CATEGORY_CHOICES,
        "current_category": current_category,
    })


@login_required
def post_detail(request, slug):
    """View a single blog post."""
    post = get_object_or_404(Blog, slug=slug, author=request.user)
    return render(request, "blog/post_detail.html", {"post": post})


@login_required
def post_delete(request, slug):
    """Delete a blog post (POST only)."""
    post = get_object_or_404(Blog, slug=slug, author=request.user)
    if request.method == "POST":
        title = post.title
        post.delete()
        messages.success(request, f'"{title}" has been deleted.')
        return redirect("blog:post_list")
    return redirect("blog:post_detail", slug=slug)


@login_required
def category_posts(request, category):
    """Posts filtered by category string."""
    posts = Blog.objects.filter(author=request.user, category=category)
    return render(request, "blog/post_list.html", {
        "posts": posts,
        "categories": Blog.CATEGORY_CHOICES,
        "current_category": category,
    })
