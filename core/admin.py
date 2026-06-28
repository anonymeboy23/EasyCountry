from django.contrib import admin

from .models import Article, ArticleCategory, Conversation, Country, LocalService, Message, Profile, University


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_type', 'country', 'city', 'is_verified')
    list_filter = ('user_type', 'country', 'is_verified')
    search_fields = ('user__username', 'user__email', 'city', 'phone')


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'capital', 'is_featured')
    list_filter = ('is_featured',)
    search_fields = ('name', 'capital')


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'city', 'is_featured')
    list_filter = ('country', 'is_featured')
    search_fields = ('name', 'city', 'programs')


@admin.register(ArticleCategory)
class ArticleCategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'price', 'city', 'is_available', 'is_reported', 'created_at')
    list_filter = ('is_available', 'is_reported', 'condition', 'category')
    search_fields = ('title', 'description', 'city', 'owner__username')
    date_hierarchy = 'created_at'


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('article', 'buyer', 'seller', 'updated_at')
    list_filter = ('updated_at',)
    search_fields = ('article__title', 'buyer__username', 'seller__username')
    inlines = [MessageInline]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'sender', 'created_at', 'read_at')
    list_filter = ('created_at', 'read_at')
    search_fields = ('body', 'sender__username')


@admin.register(LocalService)
class LocalServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'service_type', 'country', 'city', 'is_verified')
    list_filter = ('service_type', 'country', 'is_verified')
    search_fields = ('name', 'city', 'description')
