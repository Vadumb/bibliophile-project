from django.shortcuts import render
from django.http import HttpResponse
from rest_framework import viewsets
from .models import Book, Author, Publisher, Bibliophile, Collection, Volume, Region, City
from .serializers import BookSerializer, AuthorSerializer, PublisherSerializer, BibliophileSerializer, CollectionSerializer, VolumeSerializer, RegionSerializer, CitySerializer

def index(request) :
    return HttpResponse("Тут будут надрачивать на разные книжки")

class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

class PublisherViewSet(viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer

class BibliophileViewSet(viewsets.ModelViewSet):
    queryset = Bibliophile.objects.all()
    serializer_class = BibliophileSerializer

class CollectionViewSet(viewsets.ModelViewSet):
    queryset = Collection.objects.all()
    serializer_class = CollectionSerializer

class VolumeViewSet(viewsets.ModelViewSet):
    queryset = Volume.objects.all()
    serializer_class = VolumeSerializer

class RegionViewSet(viewsets.ModelViewSet):
    queryset = Region.objects.all()
    serializer_class = RegionSerializer

class CityViewSet(viewsets.ModelViewSet):
    queryset = City.objects.all()
    serializer_class = CitySerializer