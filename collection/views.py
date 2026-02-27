from django.shortcuts import render
from django.http import HttpResponse
from rest_framework import viewsets, filters, permissions
from .models import Book, Author, Publisher, Bibliophile, Collection, Volume, Region, City
from .serializers import BookSerializer, AuthorSerializer, PublisherSerializer, BibliophileSerializer, CollectionSerializer, VolumeSerializer, RegionSerializer, CitySerializer 
from .mixins import AuthPermissionMixin
from django.contrib.auth.models import User
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.db.models import Sum, Count
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
import django_filters


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user(request):
    user = request.user
    
    try:
        bibliophile = Bibliophile.objects.get(user=user)
        bibliophile_data = BibliophileSerializer(bibliophile).data
    except Bibliophile.DoesNotExist:
        bibliophile_data = None
    
    return Response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'is_staff': user.is_staff,
        'bibliophile': bibliophile_data
    })

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    try:
        # 1. Создаём пользователя
        user = User.objects.create_user(
            username=request.data['username'],
            password=request.data['password'],
            email=request.data.get('email', ''),
            first_name=request.data['first_name'],
            last_name=request.data['last_name']
        )
        
        # 2. Создаём библиофила
        bibliophile = Bibliophile.objects.create(
            user=user,
            gender=request.data['gender'],
            birth_year=request.data['birth_year'],
            join_year=request.data['join_year'],
            city_id=request.data.get('city'),
            address=request.data.get('address', ''),
            phone=request.data.get('phone', '')
        )
        # 3. Сразу после регистрации генерируем токен для автоматического входа
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Регистрация успешна',
            'access': str(refresh.access_token),
            'refresh': str(refresh)
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

class CollectionFilter(django_filters.FilterSet):
    acquired_date__gte = django_filters.DateFilter(field_name='acquired_date', lookup_expr='gte')
    acquired_date__lte = django_filters.DateFilter(field_name='acquired_date', lookup_expr='lte')
    acquired_date__year = django_filters.NumberFilter(field_name='acquired_date', lookup_expr='year')
    acquired_date__month = django_filters.NumberFilter(field_name='acquired_date', lookup_expr='month')
    
    class Meta:
        model = Collection
        fields = ['acquired_date', 'condition', 'book', 'bibliophile']


class BookViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Book.objects.all()       
    serializer_class = BookSerializer
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    ordering_fields = ['publish_year', 'title', 'id', 'author__last_name', 'publisher__name']
    search_fields = ['title', 'author__last_name', 'publish_year', 'publisher__name']
    
    def get_queryset(self):
        print("GET PARAMS:", self.request.query_params)
        queryset = super().get_queryset()
        
        author_id = self.request.query_params.get('author')
        if author_id:
            queryset = queryset.filter(author_id=author_id)
        
        # Пока без Coalesce
        queryset = queryset.annotate(
            total_pages=Sum('volumes__pages')
        )
        
        return queryset
    
    def get_permissions(self):
        if self.action == 'list' or self.action == 'retrieve':
            return [permissions.AllowAny()]
        return super().get_permissions()

class AuthorViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    ordering_fields = ['last_name', 'birth_year']
    search_fields = ['last_name', 'first_name', 'patronymic', 'birth_year']
    
    def get_queryset(self):
        return super().get_queryset().annotate(
            books_count=Count('book')
        )
    
    def get_permissions(self):
        if self.action == 'list' or self.action == 'retrieve':
            return [permissions.AllowAny()]
        return super().get_permissions()
    
class PublisherViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    ordering_fields = ['name', 'city__name', 'city__region__name', 'founded_year']
    search_fields = ['name', 'city__name', 'description']

    def get_permissions(self):
        if self.action == 'list' or self.action == 'retrieve':
            return [permissions.AllowAny()]
        return super().get_permissions()

class BibliophileViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Bibliophile.objects.all()
    serializer_class = BibliophileSerializer

    def get_permissions(self):
        if self.action == 'list':
            return [permissions.AllowAny()]  # Список доступен всем
        return super().get_permissions()
    
class CollectionViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Collection.objects.all()
    serializer_class = CollectionSerializer
    filter_backends = [filters.OrderingFilter, DjangoFilterBackend]
    ordering_fields = ['acquired_date', 'condition', 'book__title', 'book__author__last_name']
    filterset_class = CollectionFilter
    
    def get_queryset(self):
        # Только для авторизованных пользователей
        if not self.request.user.is_authenticated:
            return Collection.objects.none()
        
        try:
            bibliophile = Bibliophile.objects.get(user=self.request.user)
            # Админам можно всё, остальным только своё
            if self.request.user.is_staff:
                return Collection.objects.all()
            return Collection.objects.filter(bibliophile=bibliophile)
        except Bibliophile.DoesNotExist:
            return Collection.objects.none()
    
    def perform_create(self, serializer):
        # Автоматически проставляем библиофила при создании
        bibliophile = Bibliophile.objects.get(user=self.request.user)
        serializer.save(bibliophile=bibliophile)
    
    def perform_update(self, serializer):
        # Проверяем, что редактируют свою коллекцию
        instance = self.get_object()
        if instance.bibliophile.user != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("Нельзя редактировать чужую коллекцию")
        serializer.save()
    
    def perform_destroy(self, instance):
        # Проверяем, что удаляют свою коллекцию
        if instance.bibliophile.user != self.request.user and not self.request.user.is_staff:
            raise PermissionDenied("Нельзя удалять чужую коллекцию")
        instance.delete()

class VolumeViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Volume.objects.all()
    serializer_class = VolumeSerializer

class RegionViewSet(viewsets.ModelViewSet):
    queryset = Region.objects.all()
    serializer_class = RegionSerializer
    permission_classes = [permissions.AllowAny]

class CityViewSet(viewsets.ModelViewSet):
    queryset = City.objects.all()
    serializer_class = CitySerializer
    permission_classes = [permissions.AllowAny]

    filter_backends = [filters.SearchFilter]
    search_fields = ['name']

    def get_queryset(self):
        queryset = City.objects.all()
        region_id = self.request.query_params.get('region')
        if region_id:
            queryset = queryset.filter(region_id=region_id)
        return queryset