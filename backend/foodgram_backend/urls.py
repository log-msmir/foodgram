from django.conf import settings
from django.contrib import admin
from django.urls import path, include, re_path

from food.views import RecipeShortLinkView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    #re_path(r'^s/(?P<short_path>[^/]+)/?$', RecipeShortLinkView.as_view()),
    path('s/<short_path>/', RecipeShortLinkView.as_view())
]

if settings.DEBUG:
    from django.conf.urls.static import static

    urlpatterns += static(
        settings.STATIC_URL, document_root=settings.STATIC_ROOT
    )
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )
