from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('inscription/', views.register, name='register'),
    path('connexion/', views.EasyCountryLoginView.as_view(), name='login'),
    path('deconnexion/', views.EasyCountryLogoutView.as_view(), name='logout'),
    path('tableau-de-bord/', views.dashboard, name='dashboard'),
    path('profil/modifier/', views.profile_edit, name='profile_edit'),
    path('vendeurs/<str:username>/', views.seller_profile, name='seller_profile'),
    path('messages/', views.inbox, name='inbox'),
    path('messages/<int:pk>/', views.conversation_detail, name='conversation_detail'),
    path('marketplace/', views.marketplace, name='marketplace'),
    path('marketplace/publier/', views.article_create, name='article_create'),
    path('marketplace/<int:pk>/', views.article_detail, name='article_detail'),
    path('marketplace/<int:pk>/contacter/', views.conversation_start, name='conversation_start'),
    path('marketplace/<int:pk>/modifier/', views.article_update, name='article_update'),
    path('marketplace/<int:pk>/supprimer/', views.article_delete, name='article_delete'),
    path('pays/', views.countries, name='countries'),
    path('universites/', views.universities, name='universities'),
    path('services/', views.services, name='services'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
