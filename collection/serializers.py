from django.db.models import Sum
from rest_framework import serializers
from .models import Author, Publisher, Bibliophile, Collection, Volume, Book, Region, City


# Простейшие сериализаторы (fields = '__all__')

class BookSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField()
    publisher = serializers.StringRelatedField()
    cover_url = serializers.SerializerMethodField()
    volumes_count = serializers.IntegerField(source='volumes.count', read_only=True)
    total_pages = serializers.SerializerMethodField()  # Применяем methodField 

    # Для POST - скрытые поля ID
    author_id = serializers.PrimaryKeyRelatedField(
        queryset=Author.objects.all(), 
        source='author', 
        write_only=True
    )
    publisher_id = serializers.PrimaryKeyRelatedField(
        queryset=Publisher.objects.all(), 
        source='publisher', 
        write_only=True
    )

    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'author_id', 'publisher', 'publisher_id', 'publish_year', 
                 'cover', 'cover_url', 'isbn', 'description', 
                 'volumes_count', 'total_pages']

    def get_cover_url(self, obj):
        if obj.cover:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.cover.url)
            return obj.cover.url
        return None
    
    def get_total_pages(self, obj):
        # Получаем значение из аннотации или считаем вручную
        if hasattr(obj, 'total_pages'):
            return obj.total_pages
        # fallback на ручной подсчет если аннотация не сработала
        return obj.volumes.aggregate(total=Sum('pages'))['total'] or 0

class AuthorSerializer(serializers.ModelSerializer):
    books_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Author
        fields = ['id', 'first_name', 'last_name', 'patronymic', 'birth_year', 'biography', 'books_count']

class PublisherSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source='city.name', read_only=True)
    region_name = serializers.CharField(source='city.region.name', read_only=True)
    
    class Meta:
        model = Publisher
        fields = ['id', 'name', 'city', 'city_name', 'region_name', 'founded_year', 
                 'website', 'phone', 'email', 'description']

class BibliophileSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source='city.name', read_only=True)

    class Meta:
        model = Bibliophile
        fields = ['id', 'user', 'gender', 'birth_year', 'join_year', 
                 'city', 'city_name', 'address', 'phone', 'avatar']

class CollectionSerializer(serializers.ModelSerializer):
    # Для GET - отдаем всю книгу
    book = BookSerializer(read_only=True)
    # Для POST/PATCH - принимаем ID
    book_id = serializers.IntegerField(write_only=True, required=True)
    bibliophile = BibliophileSerializer(read_only=True)
    
    class Meta:
        model = Collection
        fields = ['id', 'bibliophile', 'book', 'book_id', 'acquired_date', 'condition', 'notes']

class VolumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Volume
        fields = '__all__'

class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = '__all__'

class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = '__all__'
