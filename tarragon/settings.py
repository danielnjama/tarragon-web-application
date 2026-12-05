from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, ["localhost", "127.0.0.1"]),
    CSRF_TRUSTED_ORIGINS=(list, []),
    DB_ENGINE=(str, "sqlite"),
    CONTACT_FORM_ENABLED=(bool, True),
    CAPTCHA_ENABLED=(bool, True),
    WHITENOISE_MAX_AGE=(int, 60),
    QUOTE_RECIPIENTS=(list, []),
    HOMEPAGE_BOOKMARK_COUNT=(int, 5),
    EMAIL_BACKEND=(str, "django.core.mail.backends.console.EmailBackend"),
    EMAIL_HOST=(str, "localhost"),
    EMAIL_PORT=(int, 587),
    EMAIL_USE_TLS=(bool, True),
    EMAIL_HOST_USER=(str, ""),
    EMAIL_HOST_PASSWORD=(str, ""),
    MEDIA_ROOT=(str, str(BASE_DIR / "media")),
)
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env("SECRET_KEY", default="insecure-dev-key-change-me")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env("CSRF_TRUSTED_ORIGINS")
# YouTube refuses embedded videos (Error 153) when the page sends no referrer.
# Django's default ("same-origin") sends none to YouTube, so this setting is needed.
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

# ---- Business details (shown on site, used in SEO markup) -------------------
SITE_NAME = env("SITE_NAME", default="Tarragon Automation Hub")
SITE_URL = env("SITE_URL", default="http://localhost:8000").rstrip("/")
COMPANY_PHONE = env("COMPANY_PHONE", default="+254 729 678 763")
COMPANY_EMAIL = env("COMPANY_EMAIL", default="tarragonhub@gmail.com")
COMPANY_ADDRESS = env("COMPANY_ADDRESS", default="Annex, Eldoret, Kenya")
# International digits only, e.g. 254729678763. Leave empty to hide the button.
WHATSAPP_NUMBER = env("WHATSAPP_NUMBER", default="")
# Social media links (full web addresses). Leave empty to hide that icon.
SOCIAL_FACEBOOK = env("SOCIAL_FACEBOOK", default="")
SOCIAL_X = env("SOCIAL_X", default="")
SOCIAL_INSTAGRAM = env("SOCIAL_INSTAGRAM", default="")
SOCIAL_TIKTOK = env("SOCIAL_TIKTOK", default="")
SOCIAL_YOUTUBE = env("SOCIAL_YOUTUBE", default="")

# ---- Feature switches ------------------------------------------------------
CONTACT_FORM_ENABLED = env("CONTACT_FORM_ENABLED")  # False hides the form site-wide
CAPTCHA_ENABLED = env("CAPTCHA_ENABLED")            # simple human check on the form
QUOTE_RECIPIENTS = env("QUOTE_RECIPIENTS")          # comma-separated emails
HOMEPAGE_BOOKMARK_COUNT = env("HOMEPAGE_BOOKMARK_COUNT")

INSTALLED_APPS = [
    "jazzmin",  # must come before django.contrib.admin
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "core",
    "services",
    "portfolio",
    "inquiries",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "tarragon.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.site",
            ],
        },
    },
]

WSGI_APPLICATION = "tarragon.wsgi.application"

# ---- Database: SQLite or MySQL, chosen in .env -----------------------------
if env("DB_ENGINE") == "mysql":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": env("DB_NAME"),
            "USER": env("DB_USER"),
            "PASSWORD": env("DB_PASSWORD"),
            "HOST": env("DB_HOST", default="localhost"),
            "PORT": env("DB_PORT", default="3306"),
            "OPTIONS": {"charset": "utf8mb4"},
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / env("SQLITE_NAME", default="db.sqlite3"),
        }
    }

# Cache keeps the homepage image pool in memory/files so the database is not
# queried on every visit. Files are stored under the project folder.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": BASE_DIR / "cache",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# English only, Kenyan time.
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = False
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    # Compressed (gzip/brotli-ready) static files, served by WhiteNoise.
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}


# Uploaded photos. On cPanel point MEDIA_ROOT at public_html/media so Apache
# serves files directly (fast, cacheable). See deploy/DEPLOY.md.
MEDIA_URL = "/media/"
MEDIA_ROOT = env("MEDIA_ROOT")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---- Email (quote requests) ------------------------------------------------
EMAIL_BACKEND = env("EMAIL_BACKEND")
EMAIL_HOST = env("EMAIL_HOST")
EMAIL_PORT = env("EMAIL_PORT")
EMAIL_USE_TLS = env("EMAIL_USE_TLS")
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = f"{SITE_NAME} <{COMPANY_EMAIL}>"

# ---- Production hardening (active when DEBUG=False) ------------------------
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True

# ---- Admin look (Jazzmin) ---------------------------------------------------
JAZZMIN_SETTINGS = {
    "site_title": SITE_NAME,
    "site_header": SITE_NAME,
    "site_brand": "Tarragon Hub",
    "welcome_sign": "Welcome to the Tarragon content desk",
    "copyright": SITE_NAME,
    "search_model": ["portfolio.Project", "services.Service"],
    "topmenu_links": [
        {"name": "View website", "url": "/", "new_window": True},
        {"name": "Enquiries", "model": "inquiries.Inquiry"},
    ],
    "order_with_respect_to": ["portfolio", "services", "inquiries", "auth"],
    "custom_css": "admin/css/tarragon_admin.css",
    "show_ui_builder": False,
}
JAZZMIN_UI_TWEAKS = {
    "navbar": "navbar-dark",
    "sidebar": "sidebar-dark-warning",
    "accent": "accent-warning",
    "theme": "default",
    "button_classes": {
        "primary": "btn-warning",
        "secondary": "btn-outline-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    },
}
