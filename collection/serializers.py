from rest_framework import serializers
from .models import Author, Publisher, Bibliophile, Collection, Volume, Book, Region, City

# Простейшие сериализаторы (fields = '__all__')

# BookSerializer уже есть, оставляем как есть
class BookSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField()

    class Meta:
        model = Book
        fields = '__all__'
        
class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = '__all__'

class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        fields = '__all__'

class BibliophileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bibliophile
        fields = '__all__'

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
