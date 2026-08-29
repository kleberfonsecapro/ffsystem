"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView, TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", include("dashboard.urls")),
    path("users/", include("users.urls")),
    path("finance/", include("finance.urls")),
    path("shopping/", include("shopping.urls")),
    path("intelligence/", include("intelligence.urls")),
    path("sw.js", TemplateView.as_view(template_name="sw.js", content_type="application/javascript"), name="service-worker"),
    path("accounts/login/", RedirectView.as_view(url="/users/login/", query_string=True), name="legacy-login"),
    path("accounts/logout/", RedirectView.as_view(url="/users/logout/", query_string=True), name="legacy-logout"),
    path("accounts/register/", RedirectView.as_view(url="/users/login/", query_string=True), name="legacy-register"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
