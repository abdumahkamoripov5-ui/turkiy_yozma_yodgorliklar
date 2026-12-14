from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.http import FileResponse, Http404
from django.views.generic import RedirectView
from django.views.static import serve as serve_file
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from korpus import api as korpus_api
from korpus import mvp_api
from korpus import research_api
from korpus import seo
from korpus.analytics import PageEventView
from korpus import translation_api

# ── DRF Router ────────────────────────────────────────────────────────────────
router = DefaultRouter()
router.register(r'monuments', korpus_api.MonumentViewSet, basename='monument')
router.register(r'words', mvp_api.WordViewSet, basename='word')
router.register(r'books', mvp_api.BookViewSet, basename='book')
router.register(r'lessons', mvp_api.LessonViewSet, basename='lesson')
router.register(r'research', mvp_api.ResearchViewSet, basename='research-work')
router.register(r'polls', mvp_api.PollViewSet, basename='poll')
router.register(r'sources', mvp_api.SourceViewSet, basename='source')
router.register(r'corpus-sources', mvp_api.CorpusSourceViewSet, basename='corpus-source')
router.register(r'notifications', mvp_api.NotificationViewSet, basename='notification')
router.register(r'subscriptions', mvp_api.SubscriptionViewSet, basename='subscription')
router.register(r'progress', mvp_api.ProgressViewSet, basename='progress')
router.register(r'workspace/items', research_api.WorkspaceViewSet, basename='workspace-item')


def react_index(request):
    """Serve React SPA index.html. Assets (/app/assets/*) are handled by static()."""
    index = settings.REACT_BUILD_DIR / 'index.html'
    if index.exists():
        response = FileResponse(open(index, 'rb'), content_type='text/html')
        response['Content-Security-Policy'] = settings.CONTENT_SECURITY_POLICY
        return response
    raise Http404("React build topilmadi. cd frontend && npm run build")


urlpatterns = [
    # Django admin
    path('django-admin/', admin.site.urls),

    # ── REST API v2 ───────────────────────────────────────────────────────────
    path('api/v2/auth/token/',         korpus_api.CustomTokenObtainPairView.as_view(), name='token-obtain'),
    path('api/v2/auth/register/', mvp_api.RegisterView.as_view(), name='register'),
    path('api/v2/auth/verify-email/', mvp_api.VerifyEmailView.as_view(), name='verify-email'),
    path('api/v2/auth/verify-email/send/', mvp_api.SendVerificationView.as_view(), name='send-verification'),
    path('api/v2/auth/password-reset/', mvp_api.PasswordResetRequestView.as_view(), name='password-reset'),
    path('api/v2/auth/password-reset/confirm/', mvp_api.PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('api/v2/account/', mvp_api.AccountView.as_view(), name='account'),
    path('api/v2/search/', mvp_api.UnifiedSearchView.as_view(), name='unified-search'),
    path('api/v2/health/', mvp_api.HealthView.as_view(), name='mvp-health'),
    # OpenAPI tavsifi (TZ 5-bo'lim)
    path('api/schema/', SpectacularAPIView.as_view(), name='api-schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='api-schema'), name='api-docs'),
    path('api/v2/research/search/', research_api.ResearchSearchView.as_view()),
    path('api/v2/research/frequency/', research_api.ResearchFrequencyView.as_view()),
    path('api/v2/research/collocations/', research_api.ResearchCollocationsView.as_view()),
    path('api/v2/research/options/', research_api.ResearchOptionsView.as_view()),
    path('api/v2/research/quality/', research_api.CorpusQualityView.as_view()),
    path('api/v2/research/morphology/', research_api.MorphologyView.as_view()),
    path('api/v2/research/variants/', research_api.ReadingVariantsView.as_view()),
    path('api/v2/research/suggestions/', research_api.EditorialSuggestionView.as_view()),
    path('api/v2/translations/generate/', translation_api.GoogleTranslationDraftView.as_view(), name='translation-generate'),
    path('api/v2/translations/<str:language>/', translation_api.PublishedTranslationCatalogView.as_view(), name='translation-catalog'),
    path('api/v2/research/export/', research_api.ResearchCorpusExportView.as_view()),
    path('api/v2/workspace/export/', research_api.WorkspaceExportView.as_view()),
    # Aniq /research/... yo'llari router'dan oldin turadi, aks holda detail-marshrut
    # "search" kabi nomlarni pk sifatida ushlab qoladi.
    path('api/v2/', include(router.urls)),
    path('api/v2/analytics/event/', PageEventView.as_view(), name='analytics-event'),
    path('api/v2/auth/token/refresh/', TokenRefreshView.as_view(),                     name='token-refresh'),
    path('api/v2/submit/',             korpus_api.SubmissionCreateView.as_view(),       name='v2-submit'),
    path('api/v2/settings/',           korpus_api.SiteSettingsView.as_view(),           name='v2-settings'),
    path('api/v2/export/',             korpus_api.ExportView.as_view(),                 name='v2-export'),
    path('api/v2/submission-image/<int:pk>/', korpus_api.SubmissionImageView.as_view(), name='v2-submission-image'),

    # ── React SPA ─────────────────────────────────────────────────────────────
    # /app/assets/* — React build fayllari. static() faqat DEBUG'da ishlaydi,
    # shuning uchun production'da ham doim serve_file orqali uzatiladi.
    # /app/<any-route> — React client-side routing, all return index.html
    re_path(r'^app/assets/(?P<path>.*)$', serve_file,
            {'document_root': settings.REACT_BUILD_DIR / 'assets'}),
    path('app/vite.svg', serve_file, {'document_root': settings.REACT_BUILD_DIR, 'path': 'vite.svg'}),
    path('app/meros.svg', serve_file, {'document_root': settings.REACT_BUILD_DIR, 'path': 'meros.svg'}),
    # Ovozli qoʻllanma: statik sahifa va audio. Fayllar backend/templates/qollanma da —
    # vercel.json funksiya paketiga aynan shu papkani kiritadi (frontend/dist emas).
    path('app/qollanma/', serve_file, {'document_root': settings.BASE_DIR / 'templates' / 'qollanma', 'path': 'index.html'}),
    re_path(r'^app/qollanma/(?P<path>.+)$', serve_file, {'document_root': settings.BASE_DIR / 'templates' / 'qollanma'}),
    re_path(r'^app/(?!assets/).*$', react_index),

    # ── SEO: sitemap va robots ────────────────────────────────────────────────
    path('sitemap.xml', seo.sitemap, name='sitemap'),
    path('robots.txt', seo.robots, name='robots'),

    # ── Bosh sahifa: saytga yo'naltirish (lokalda /app/, prodda Vercel) ───────
    path('', RedirectView.as_view(url=settings.FRONTEND_URL, permanent=False)),

] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Yuklangan fayllar lokal diskda bo'lsa (S3/R2 ulanmagan), ularni Django o'zi uzatadi.
# static() faqat DEBUG=True'da ishlaydi — production'da rasmlar 404 bo'lib qolardi.
if not settings.AWS_STORAGE_BUCKET_NAME:
    urlpatterns.append(
        re_path(r'^media/(?P<path>.*)$', serve_file, {'document_root': settings.MEDIA_ROOT})
    )
