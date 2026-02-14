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

class BookViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Book.objects.all()       
    serializer_class = BookSerializer
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    ordering_fields = ['publish_year', 'title', 'id', 'author__last_name']
    search_fields = ['title', 'author__last_name', 'publish_year']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        author_id = self.request.query_params.get('author')
        if author_id:
            queryset = queryset.filter(author_id=author_id)
        return queryset

class AuthorViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

class PublisherViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer

class BibliophileViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Bibliophile.objects.all()
    serializer_class = BibliophileSerializer

class CollectionViewSet(AuthPermissionMixin, viewsets.ModelViewSet):
    queryset = Collection.objects.all()
    serializer_class = CollectionSerializer
    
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