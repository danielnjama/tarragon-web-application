"""Homepage bookmarked-image pool.

How it works:
- Every image bookmarked in the admin is collected into a small list (URL, alt text, link).
- The list is cached, so visits do not query the database for it.
- On each page load, N items are picked at random from the cached list (N = HOMEPAGE_BOOKMARK_COUNT).
- The cache is cleared automatically whenever a project or image is saved or deleted.

Cost: with 1,000 bookmarked images the cached list is a few hundred KB of text in memory and
the page still renders only N images. Random picking is fast regardless of pool size.
"""

import random

from django.conf import settings
from django.core.cache import cache

POOL_KEY = "homepage_bookmark_pool_v1"
POOL_TTL = 60 * 60 * 24  # one day; the cache is also cleared on every change


def build_pool():
    from portfolio.models import Project, ProjectMedia

    pool = []
    covers = Project.objects.filter(is_published=True, bookmark_cover=True)
    for project in covers:
        pool.append(
            {
                "url": project.cover_image.url,
                "alt": project.cover_alt or project.title,
                "caption": project.title,
                "link": project.get_absolute_url(),
            }
        )

    images = ProjectMedia.objects.filter(
        bookmarked=True,
        kind=ProjectMedia.Kind.IMAGE,
        project__is_published=True,
    ).select_related("project")
    for media in images:
        pool.append(
            {
                "url": media.image.url,
                "alt": media.alt_text or media.project.title,
                "caption": media.project.title,
                "link": media.project.get_absolute_url(),
            }
        )
    return pool


def get_pool():
    pool = cache.get(POOL_KEY)
    if pool is None:
        pool = build_pool()
        cache.set(POOL_KEY, pool, POOL_TTL)
    return pool


def pick(count=None):
    """Return up to `count` different random items from the pool."""
    if count is None:
        count = settings.HOMEPAGE_BOOKMARK_COUNT
    pool = get_pool()
    return random.sample(pool, min(count, len(pool)))


def invalidate():
    cache.delete(POOL_KEY)
