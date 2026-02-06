"""
URL configuration for bibliophile_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from collection.views import BookViewSet, AuthorViewSet, PublisherViewSet, BibliophileViewSet, CollectionViewSet, VolumeViewSet, RegionViewSet, CityViewSet

# Создаем роутер
router = DefaultRouter()
router.register(r'books', BookViewSet)
router.register(r'authors', AuthorViewSet)
router.register(r'publishers', PublisherViewSet)
router.register(r'bibliophiles', BibliophileViewSet)
router.register(r'collections', CollectionViewSet)
router.register(r'volumes', VolumeViewSet)
router.register(r'regions', RegionViewSet)
router.register(r'cities', CityViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('collection/', include('collection.urls')), 
    path('api/', include(router.urls)),
]
