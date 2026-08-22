# Smart AI Blog Generator

A production-ready Django 5 blog platform that uses AI (via OpenRouter API) to generate, refine, and manage blog content. Built with Bootstrap 5 for a polished, responsive UI.

---

## 1. Project Analysis

**Problem:** Content creators need a fast way to draft, polish, and publish blog posts without staring at a blank page.

**Solution:** A Django web app that lets users prompt an AI model (through OpenRouter) to generate full blog posts — including title, body, tags, and excerpt — then edit, categorise, and publish them through a standard CMS workflow.

**Target Users:** Solo bloggers, small marketing teams, developers who want an AI writing assistant with a self-hosted option.

---

## 2. Architecture Overview

```
┌──────────────────────────────────────────────────────────┐
│                        CLIENT                            │
│   Browser ─► Bootstrap 5 UI ─► Django Templates          │
└──────────────┬───────────────────────────────────────────┘
               │ HTTP
┌──────────────▼───────────────────────────────────────────┐
│                    DJANGO 5 SERVER                        │
│                                                          │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐  ┌────────┐  │
│  │   core   │  │ accounts │  │   blog    │  │ai_engine│  │
│  │          │  │          │  │           │  │         │  │
│  │ Landing  │  │ Login    │  │ CRUD      │  │ Generate│  │
│  │ About    │  │ Register │  │ List/Det  │  │ Refine  │  │
│  │ Contact  │  │ Profile  │  │ Category  │  │ Summarise│ │
│  │ Layout   │  │ Logout   │  │ Tags      │  │ Logs    │  │
│  └──────────┘  └──────────┘  └───────────┘  └────┬────┘  │
│                                                  │       │
│                              ┌────────────────────▼─────┐│
│                              │  OpenRouter API Client   ││
│                              └──────────────────────────┘│
│                                                          │
│  ┌───────────────────────────────────────────────────┐   │
│  │         SQLite (dev) / PostgreSQL (prod)           │   │
│  └───────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────┘
```

---

## 3. Django Apps

| App | Responsibility |
|-----|---------------|
| **core** | Base templates, landing page, static pages (about, contact), global context processors |
| **accounts** | Registration, login, logout, password reset, user profile |
| **blog** | Post CRUD, categories, tags, public listing, detail view, dashboard |
| **ai_engine** | OpenRouter API client, prompt templates, generation/refinement endpoints, usage logs |

---

## 4. Database Design

```
┌─────────────┐       ┌──────────────┐
│    User      │       │   Profile    │
│ (built-in)   │──1:1──│              │
│              │       │ bio          │
│              │       │ avatar       │
│              │       │ website      │
└──────┬───────┘       └──────────────┘
       │ 1:N
┌──────▼───────┐       ┌──────────────┐
│    Post      │──N:1──│  Category    │
│              │       │              │
│ title        │       │ name         │
│ slug         │       │ slug         │
│ content      │       │ description  │
│ excerpt      │       └──────────────┘
│ featured_img │
│ status       │       ┌──────────────┐
│ is_ai        │──N:M──│    Tag       │
│ ai_prompt    │       │              │
│ created_at   │       │ name         │
│ updated_at   │       │ slug         │
│ published_at │       └──────────────┘
└──────┬───────┘
       │ 1:N
┌──────▼───────────┐
│ AIGenerationLog  │
│                  │
│ prompt           │
│ model_used       │
│ tokens_used      │
│ response_preview │
│ created_at       │
└──────────────────┘
```

---

## 5. Folder Structure

```
smart_ai_blog/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── config/                  # Project settings package
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── core/                    # Landing, layout, static pages
│   ├── __init__.py
│   ├── views.py
│   ├── urls.py
│   ├── context_processors.py
│   └── templates/
│       ├── base.html
│       ├── partials/
│       │   ├── _navbar.html
│       │   └── _footer.html
│       └── core/
│           ├── home.html
│           ├── about.html
│           └── contact.html
│
├── accounts/                # Auth & profiles
│   ├── __init__.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   ├── admin.py
│   └── templates/accounts/
│
├── blog/                    # Blog CRUD
│   ├── __init__.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   ├── admin.py
│   └── templates/blog/
│
├── ai_engine/               # AI integration
│   ├── __init__.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── client.py           # OpenRouter HTTP client
│   ├── prompts.py           # Prompt templates
│   ├── admin.py
│   └── templates/ai_engine/
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── images/
│       └── logo.svg
│
├── media/                   # User uploads
│   └── posts/
│
└── templates/               # Global overrides (errors, etc.)
    ├── 404.html
    └── 500.html
```

---

## 6. URL Flow

| URL Pattern | View | Description |
|-------------|------|-------------|
| `/` | `core:home` | Landing page |
| `/about/` | `core:about` | About page |
| `/contact/` | `core:contact` | Contact page |
| `/accounts/register/` | `accounts:register` | Sign up |
| `/accounts/login/` | `accounts:login` | Log in |
| `/accounts/logout/` | `accounts:logout` | Log out |
| `/accounts/profile/` | `accounts:profile` | User profile |
| `/blog/` | `blog:post_list` | Public post listing |
| `/blog/<slug>/` | `blog:post_detail` | Single post |
| `/blog/create/` | `blog:post_create` | New post form |
| `/blog/<slug>/edit/` | `blog:post_edit` | Edit post |
| `/blog/<slug>/delete/` | `blog:post_delete` | Delete post |
| `/blog/category/<slug>/` | `blog:category_posts` | Posts by category |
| `/dashboard/` | `blog:dashboard` | Author dashboard |
| `/ai/generate/` | `ai_engine:generate` | AI post generation |
| `/ai/refine/` | `ai_engine:refine` | AI content refinement |

---

## 7. Authentication Flow

```
Visitor ──► /accounts/register/ ──► Create account ──► Auto-login ──► /dashboard/
Visitor ──► /accounts/login/    ──► Authenticate    ──► /dashboard/
User    ──► /accounts/logout/   ──► Session cleared  ──► /
User    ──► /accounts/profile/  ──► Update bio/avatar ──► /accounts/profile/
```

Protected views use `@login_required`. Unauthenticated users are redirected to `/accounts/login/?next=<original_url>`.

---

## 8. AI API Flow (OpenRouter)

```
User fills prompt form
        │
        ▼
POST /ai/generate/
        │
        ▼
ai_engine.client.generate_post(prompt, model)
        │
        ├──► Build system + user messages
        ├──► POST https://openrouter.ai/api/v1/chat/completions
        ├──► Parse JSON response
        ├──► Log to AIGenerationLog
        │
        ▼
Return structured data:
  { title, content, excerpt, tags[] }
        │
        ▼
Pre-fill blog/post_create form
        │
        ▼
User edits ──► Save as Draft or Publish
```

---

## 9. Project Workflow

```
Phase 1 — Scaffold        : Django project, apps, settings, URLs, base templates
Phase 2 — Models           : Category, Tag, Post, Profile, AIGenerationLog
Phase 3 — Authentication   : Register, login, logout, profile
Phase 4 — Blog CRUD        : Create/Read/Update/Delete with dashboard
Phase 5 — AI Integration   : OpenRouter client, generate/refine views
Phase 6 — Polish           : Search, pagination, SEO meta, error pages
Phase 7 — Production Prep  : PostgreSQL, gunicorn, static collection, env config
```

---

## 10. Tech Stack

- **Backend:** Python 3.12+, Django 5.1
- **Database:** SQLite (dev), PostgreSQL (prod)
- **Frontend:** Bootstrap 5.3, HTML5, CSS3, vanilla JS
- **AI:** OpenRouter API (access to GPT-4o, Claude, Llama, Mistral, etc.)
- **Deployment:** Gunicorn + Nginx (recommended)

---

## Quick Start

```bash
# Clone and enter
git clone <repo-url> && cd smart_ai_blog

# Virtual environment
python -m venv .venv && source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env   # then edit .env with your keys

# Migrate and run
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`

---

## License

MIT
