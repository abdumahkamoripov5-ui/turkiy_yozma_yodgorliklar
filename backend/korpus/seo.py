"""SEO yordamchilari: sitemap.xml, robots.txt va indekslanadigan havolalar.

TZ 6-bo'lim: ochiq sahifalar uchun sitemap, canonical va indekslanadigan
kontent talab qilinadi. Sitemap faqat nashr qilingan yozuvlarni ko'rsatadi.
"""
from django.http import HttpResponse
from django.utils import timezone
from xml.sax.saxutils import escape

from .models import Book, MediaLesson, Monument, WordEntry
from .mvp_models import ResearchWork

# Interfeys ichidagi doimiy sahifalar. Detail sahifalar bazadan qo'shiladi.
STATIC_ROUTES = [
    ('', 1.0),
    ('search', 0.8),
    ('monuments', 0.9),
    ('corpus', 0.9),
    ('words', 0.9),
    ('library', 0.8),
    ('learn', 0.8),
    ('research', 0.8),
    ('polls', 0.7),
    ('sources', 0.7),
    ('map', 0.7),
    ('timeline', 0.7),
    ('stats', 0.6),
    ('quality', 0.6),
    ('guide', 0.6),
    ('about', 0.5),
]


def frontend_base(request):
    """Frontend ildiz manzili. PUBLIC_SITE_URL berilsa — o'sha, aks holda /app/."""
    from django.conf import settings

    configured = (getattr(settings, 'PUBLIC_SITE_URL', '') or '').strip()
    if configured:
        return configured.rstrip('/') + '/'
    return request.build_absolute_uri('/app/')


def _url(base, route):
    route = route.strip('/')
    return base + (route + '/' if route else '')


def sitemap(request):
    base = frontend_base(request)
    now = timezone.now().date().isoformat()
    entries = [(route, priority, now) for route, priority in STATIC_ROUTES]

    def add(prefix, queryset, priority):
        for obj in queryset.only('pk'):
            entries.append((f'{prefix}/{obj.pk}', priority, now))

    add('monuments', Monument.objects.filter(status='Chop etilgan'), 0.8)
    add('words', WordEntry.objects.filter(published=True), 0.7)
    add('library', Book.objects.filter(published=True), 0.7)
    add('learn', MediaLesson.objects.filter(published=True), 0.7)

    seen = set()
    rows = []
    for route, priority, lastmod in entries:
        loc = _url(base, route)
        if loc in seen:
            continue
        seen.add(loc)
        rows.append(
            '<url><loc>{}</loc><lastmod>{}</lastmod><changefreq>weekly</changefreq>'
            '<priority>{:.1f}</priority></url>'.format(escape(loc), lastmod, priority)
        )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + '\n'.join(rows)
        + '\n</urlset>\n'
    )
    return HttpResponse(xml, content_type='application/xml; charset=utf-8')


def robots(request):
    base = frontend_base(request)
    body = (
        'User-agent: *\n'
        'Allow: /\n'
        'Disallow: /django-admin/\n'
        'Disallow: /api/\n'
        'Disallow: /app/saved\n'
        'Disallow: /app/submit\n'
        f'Sitemap: {request.build_absolute_uri("/sitemap.xml")}\n'
        f'Host: {base.split("://", 1)[-1].split("/", 1)[0]}\n'
    )
    return HttpResponse(body, content_type='text/plain; charset=utf-8')
