from django.conf import settings
from django.db import models
from django.db.models import Q


class Country(models.Model):
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=8, blank=True)
    capital = models.CharField(max_length=120, blank=True)
    summary = models.TextField(blank=True)
    travel_tip = models.TextField(blank=True)
    image = models.ImageField(upload_to='countries/', blank=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Pays'
        verbose_name_plural = 'Pays'

    def __str__(self):
        return self.name


class Profile(models.Model):
    USER_TYPE_CHOICES = [
        ('client', 'Client'),
        ('seller', 'Vendeur'),
        ('both', 'Client et vendeur'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='both')
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True)
    city = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='profiles/', blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['user__username']
        verbose_name = 'Profil'
        verbose_name_plural = 'Profils'

    def __str__(self):
        return self.user.username


class University(models.Model):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='universities')
    name = models.CharField(max_length=180)
    city = models.CharField(max_length=120, blank=True)
    programs = models.CharField(max_length=255, blank=True)
    admission_info = models.TextField(blank=True)
    website = models.URLField(blank=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ['country__name', 'name']
        verbose_name = 'Universite'
        verbose_name_plural = 'Universites'

    def __str__(self):
        return self.name


class ArticleCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Categorie article'
        verbose_name_plural = 'Categories articles'

    def __str__(self):
        return self.name


class Article(models.Model):
    CONDITION_CHOICES = [
        ('new', 'Neuf'),
        ('very_good', 'Tres bon etat'),
        ('good', 'Bon etat'),
        ('used', 'Utilise'),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='articles')
    category = models.ForeignKey(ArticleCategory, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=160)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    city = models.CharField(max_length=120, blank=True)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good')
    image = models.ImageField(upload_to='articles/', blank=True)
    is_available = models.BooleanField(default=True)
    is_reported = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Article'
        verbose_name_plural = 'Articles'

    def __str__(self):
        return self.title


class Conversation(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='conversations')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='buying_conversations')
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='selling_conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [
            models.UniqueConstraint(fields=['article', 'buyer', 'seller'], name='unique_article_buyer_seller_conversation'),
            models.CheckConstraint(condition=~Q(buyer=models.F('seller')), name='buyer_and_seller_are_different'),
        ]
        verbose_name = 'Conversation'
        verbose_name_plural = 'Conversations'

    def __str__(self):
        return f'{self.article.title} - {self.buyer} / {self.seller}'


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'

    def __str__(self):
        return f'Message de {self.sender}'


class LocalService(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='services', null=True, blank=True)
    name = models.CharField(max_length=160)
    service_type = models.CharField(max_length=120)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True)
    city = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ['service_type', 'name']
        verbose_name = 'Service local'
        verbose_name_plural = 'Services locaux'

    def __str__(self):
        return self.name

