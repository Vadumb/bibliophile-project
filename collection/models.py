from django.db import models

class Region(models.Model):
    """Области РФ"""
    code = models.CharField(
        max_length=10,
        unique=True,
        verbose_name='Код области'
    )
    name = models.CharField(
        max_length=100,
        verbose_name='название области'
    )

    class Meta:
        verbose_name = 'Область'
        verbose_name_plural = 'Области'
        ordering = ['name']  #сортировка

    def __str__(self):
        return f"{self.name} ({self.code})"
    

class City(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name='Название города'
    )
    region = models.ForeignKey(
        Region,
        on_delete=models.CASCADE,
        verbose_name='Область'
    )

    class Meta:
        verbose_name = 'Город'
        verbose_name_plural = 'Города'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.region.code})"
    
    
class Publisher(models.Model):
    name = models.CharField(
        max_length=200,
        verbose_name='Название издательства'
    )
    city = models.ForeignKey(
        City,
        on_delete=models.CASCADE,
        verbose_name='Город'
    )
    founded_year = models.IntegerField(
        null=True, 
        blank=True,
        verbose_name='Год основания'
    )
    website = models.URLField(
        max_length=200,
        blank=True,  # можно оставить пустым
        verbose_name='Сайт'
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Телефон'
    )
    email = models.EmailField(
        max_length=100,
        blank=True,
        verbose_name='Email'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Описание',
        help_text='Что выпускает, специализация'  # подсказка в форме
    )
    
    class Meta:
        verbose_name = 'Издательство'
        verbose_name_plural = 'Издательства'
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
class Bibliophile(models.Model):
    GENDER_CHOICES = [
        ('M', 'Мужской'),
        ('F', 'Женский'),
        ('C', 'Кот'),
    ]
    
    user = models.OneToOneField(
        'auth.User',  
        on_delete=models.CASCADE,
        verbose_name='Аккаунт'
    )
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        verbose_name='Пол'
    )
    birth_year = models.IntegerField(
        verbose_name='Год рождения'
    )
    join_year = models.IntegerField(
        verbose_name='Год вступления в общество'
    )
    city = models.ForeignKey(
        City,
        on_delete=models.SET_NULL,  # если город удалят, оставить NULL
        null=True,
        blank=True,
        verbose_name='Город проживания'
    )
    address = models.CharField(
        max_length=300,
        verbose_name='Адрес'
    )
    phone = models.CharField(
        max_length=20,
        verbose_name='Телефон'
    )

    avatar = models.CharField(
        max_length=50,
        default='boy-avatar',
        verbose_name='Аватар'
    )
    
    class Meta:
        verbose_name = 'Книголюб'
        verbose_name_plural = 'Книголюбы'
        ordering = ['user__last_name']
    
    def __str__(self):
        return f"{self.user.last_name} {self.user.first_name}"

class Author(models.Model):
    first_name = models.CharField(
        max_length=100, 
        verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    patronymic = models.CharField(max_length=100, blank=True, verbose_name='Отчество')
    birth_year = models.IntegerField(null=True, blank=True, verbose_name='Год рождения')
    biography = models.TextField(blank=True, verbose_name='Биография')
    
    class Meta:
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'
        ordering = ['last_name', 'first_name']
    
    def __str__(self):
        # Формат: Говноедов Е.М.
        initials = f"{self.first_name[0]}.{self.patronymic[0] if self.patronymic else ''}"
        return f"{self.last_name} {initials}".strip()   

class Book(models.Model):
    title = models.CharField(
        max_length=500,
        verbose_name='Название книги'
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        verbose_name='Автор'
    )
    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.CASCADE,
        verbose_name='Издательство'
    )
    publish_year = models.IntegerField(
        verbose_name='Год издания'
    )
    cover = models.ImageField(
        upload_to='book_covers/',
        blank=True,
        verbose_name='Обложка'
    )
    isbn = models.CharField(
        max_length=17,  
        blank=True,
        verbose_name='ISBN'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )
    
    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['title']
    
    def __str__(self):
        return self.title    

class Volume(models.Model):
    book = models.ForeignKey(
        Book, 
        on_delete=models.CASCADE,
        related_name='volumes',
        verbose_name='Книга'
    )
    volume_number = models.IntegerField(verbose_name='Номер тома')
    pages = models.IntegerField(verbose_name='Количество страниц')
    
    class Meta:
        verbose_name = 'Том'
        verbose_name_plural = 'Тома'
        unique_together = [['book', 'volume_number']]
    
    def __str__(self):
        return f"{self.book.title} - Том {self.volume_number}"
    
class Collection(models.Model):
    bibliophile = models.ForeignKey(
        Bibliophile,
        on_delete=models.CASCADE,
        related_name='collection_items',
        verbose_name='Книголюб'
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='in_collections',
        verbose_name='Книга'
    )
    acquired_date = models.DateField(verbose_name='Дата приобретения')
    condition = models.IntegerField(
        max_length=50,
        choices=[
            (1, 'Новая'),
            (2, 'Хорошее'),
            (3, 'Удовлетворительное'),
            (4, 'Плохое'),
        ],
        default=2,
        verbose_name='Состояние'
    )
    notes = models.TextField(blank=True, verbose_name='Заметки')
    
    class Meta:
        verbose_name = 'Книга в коллекции'
        verbose_name_plural = 'Коллекция'
    
    def __str__(self):
        return f"{self.bibliophile} - {self.book}"