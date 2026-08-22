"""Global context variables available in every template."""


def site_context(request):
    return {
        "SITE_NAME": "Smart AI Blog",
        "SITE_TAGLINE": "AI-Powered Content Creation",
    }
