from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from blog.models import Blog

from .forms import LoginForm, ProfileForm, RegisterForm


# ────────────────────────────────────────────────
# Registration
# ────────────────────────────────────────────────
def register_view(request):
    if request.user.is_authenticated:
        return redirect("blog:dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created! Welcome aboard.")
            return redirect("blog:dashboard")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


# ────────────────────────────────────────────────
# Login
# ────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect("blog:dashboard")

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"],
            )
            if user is not None:
                login(request, user)
                # Remember me
                if not form.cleaned_data.get("remember"):
                    request.session.set_expiry(0)          # browser close
                else:
                    request.session.set_expiry(1_209_600)  # 2 weeks
                messages.success(request, f"Welcome back, {user.username}!")
                next_url = request.GET.get("next", "blog:dashboard")
                # Protect against open-redirect
                if next_url.startswith("/"):
                    return redirect(next_url)
                return redirect("blog:dashboard")
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, "accounts/login.html", {"form": form})


# ────────────────────────────────────────────────
# Logout
# ────────────────────────────────────────────────
def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, "You have been logged out.")
    return redirect("core:home")


# ────────────────────────────────────────────────
# Profile
# ────────────────────────────────────────────────
@login_required
def profile_view(request):
    profile = request.user.profile

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(
            user=request.user,
            initial={
                "first_name": request.user.first_name,
                "last_name": request.user.last_name,
                "email": request.user.email,
                "bio": profile.bio,
                "website": profile.website,
            },
        )

    user_blogs = Blog.objects.filter(author=request.user)
    return render(request, "accounts/profile.html", {
        "form": form,
        "profile": profile,
        "total_posts": user_blogs.count(),
        "published_posts": user_blogs.filter(status="published").count(),
        "ai_posts": user_blogs.filter(is_ai_generated=True).count(),
    })


# ────────────────────────────────────────────────
# Forgot password  (uses Django built-in views in urls.py)
# ────────────────────────────────────────────────
# The actual views are Django's PasswordResetView, PasswordResetDoneView,
# PasswordResetConfirmView, PasswordResetCompleteView — wired in urls.py.
