from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ArticleForm, MessageForm, ProfileForm, RegisterForm
from .models import Article, Conversation, Country, LocalService, Profile, University


class EasyCountryLoginView(LoginView):
    template_name = 'registration/login.html'


class EasyCountryLogoutView(LogoutView):
    next_page = 'core:home'


def get_or_create_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile


def home(request):
    context = {
        'featured_articles': Article.objects.select_related('owner', 'category').filter(is_available=True)[:6],
        'featured_countries': Country.objects.filter(is_featured=True)[:4],
        'featured_universities': University.objects.select_related('country').filter(is_featured=True)[:4],
        'featured_services': LocalService.objects.select_related('country').filter(is_verified=True)[:4],
    }
    return render(request, 'core/home.html', context)


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, 'Ton compte est cree. Complete ton profil quand tu veux.')
            return redirect('core:dashboard')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def dashboard(request):
    get_or_create_profile(request.user)
    articles = Article.objects.select_related('category').filter(owner=request.user)
    conversations = Conversation.objects.select_related('article', 'buyer', 'seller').filter(
        Q(buyer=request.user) | Q(seller=request.user)
    )[:5]
    return render(request, 'core/dashboard.html', {'articles': articles, 'conversations': conversations})


@login_required
def profile_edit(request):
    profile = get_or_create_profile(request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ton profil est mis a jour.')
            return redirect('core:dashboard')
    else:
        form = ProfileForm(instance=profile, user=request.user)
    return render(request, 'core/profile_form.html', {'form': form})


def seller_profile(request, username):
    profile = get_object_or_404(Profile.objects.select_related('user', 'country'), user__username=username)
    articles = Article.objects.filter(owner=profile.user, is_available=True)[:6]
    return render(request, 'core/seller_profile.html', {'profile': profile, 'articles': articles})


def marketplace(request):
    articles = Article.objects.select_related('owner', 'category').filter(is_available=True)
    query = request.GET.get('q', '').strip()
    if query:
        articles = articles.filter(Q(title__icontains=query) | Q(description__icontains=query) | Q(city__icontains=query))
    return render(request, 'core/marketplace.html', {'articles': articles, 'query': query})


def article_detail(request, pk):
    article = get_object_or_404(Article.objects.select_related('owner', 'category'), pk=pk, is_available=True)
    return render(request, 'core/article_detail.html', {'article': article})


@login_required
def article_create(request):
    get_or_create_profile(request.user)
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.owner = request.user
            article.save()
            messages.success(request, 'Ton article est publie.')
            return redirect('core:article_detail', pk=article.pk)
    else:
        form = ArticleForm()
    return render(request, 'core/article_form.html', {'form': form, 'title': 'Publier un article'})


@login_required
def article_update(request, pk):
    article = get_object_or_404(Article, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ton article est mis a jour.')
            return redirect('core:dashboard')
    else:
        form = ArticleForm(instance=article)
    return render(request, 'core/article_form.html', {'form': form, 'title': 'Modifier un article'})


@login_required
def article_delete(request, pk):
    article = get_object_or_404(Article, pk=pk, owner=request.user)
    if request.method == 'POST':
        article.delete()
        messages.success(request, 'Ton article est supprime.')
        return redirect('core:dashboard')
    return render(request, 'core/article_confirm_delete.html', {'article': article})


@login_required
def conversation_start(request, pk):
    article = get_object_or_404(Article.objects.select_related('owner'), pk=pk, is_available=True)
    if article.owner == request.user:
        messages.info(request, 'Cet article est a toi.')
        return redirect('core:article_detail', pk=article.pk)
    conversation, _ = Conversation.objects.get_or_create(article=article, buyer=request.user, seller=article.owner)
    return redirect('core:conversation_detail', pk=conversation.pk)


@login_required
def inbox(request):
    conversations = Conversation.objects.select_related('article', 'buyer', 'seller').filter(
        Q(buyer=request.user) | Q(seller=request.user)
    )
    return render(request, 'core/inbox.html', {'conversations': conversations})


@login_required
def conversation_detail(request, pk):
    conversation = get_object_or_404(
        Conversation.objects.select_related('article', 'buyer', 'seller'),
        Q(buyer=request.user) | Q(seller=request.user),
        pk=pk,
    )
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.conversation = conversation
            message.sender = request.user
            message.save()
            conversation.save()
            return redirect('core:conversation_detail', pk=conversation.pk)
    else:
        form = MessageForm()
    return render(request, 'core/conversation_detail.html', {'conversation': conversation, 'form': form})


def countries(request):
    return render(request, 'core/countries.html', {'countries': Country.objects.all()})


def universities(request):
    universities = University.objects.select_related('country')
    return render(request, 'core/universities.html', {'universities': universities})


def services(request):
    services = LocalService.objects.select_related('country')
    return render(request, 'core/services.html', {'services': services})
