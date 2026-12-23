from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy

from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from .filters import PostFilter

from .forms import PostForm
from .models import Post, Category

from django.shortcuts import render, redirect
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from datetime import date


@login_required
def category_subscribe(request, pk):
    category = Category.objects.get(pk=pk)

    if category.subscribers.filter(pk=request.user.pk).exists():
        category.subscribers.remove(request.user)
    else:
        category.subscribers.add(request.user)

    return redirect('category_news', pk=category.pk)

def category_news(request, pk):
    category = Category.objects.get(pk=pk)
    posts = Post.objects.filter(
        categories=category
    ).order_by('-created_at')

    is_subscribed = False

    if request.user.is_authenticated:
        is_subscribed = category.subscribers.filter(
            pk=request.user.pk
        ).exists()

    return render(
        request,
        'category_news.html',
        {
            'category': category,
            'posts': posts,
            'is_subscribed': is_subscribed,
        }
    )

@login_required
def become_author(request):
    user = request.user
    authors_group = Group.objects.get(name='authors')

    if not request.user.groups.filter(name='authors').exists():
        authors_group.user_set.add(user)

    return redirect('/news/')


class NewsList(ListView):
    model = Post
    queryset = Post.objects.filter(post_type='NW').order_by('-created_at')
    template_name = 'news.html'
    context_object_name = 'news'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_not_author'] = not self.request.user.groups.filter(
            name='authors'
        ).exists()
        return context


class NewsSearch(ListView):
    model = Post
    template_name = 'search.html'
    context_object_name = 'news'

    def get_queryset(self):
        queryset = Post.objects.filter(post_type='NW').order_by('-created_at')
        self.filterset = PostFilter(self.request.GET, queryset)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filterset'] = self.filterset
        return context


class ArticleList(ListView):
    model = Post
    queryset = Post.objects.filter(
        post_type='AR'
    ).order_by('-created_at')

    template_name = 'articles.html'
    context_object_name = 'articles'
    paginate_by = 10


class NewsDetail(DetailView):
    model = Post
    queryset = Post.objects.filter(post_type='NW')
    template_name = 'new.html'
    context_object_name = 'new'


# Создание общих классов создания, редактирования и удаления

class PostCreate(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'post_edit.html'

    permission_required = 'news.add_post'

    def form_valid(self, form):
        if Post.objects.filter(
            author=self.request.user.author,
            post_type="NW",
            created_at__date=date.today()
        ).count() >= 3:
            return redirect('news_list')

        return super().form_valid(form)






class PostUpdate(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'post_edit.html'

    permission_required = 'news.change_post'

    def get_queryset(self):
        return Post.objects.filter(post_type=self.post_type)


class PostDelete(DeleteView):
    model = Post
    template_name = 'post_delete.html'

    def get_queryset(self):
        return Post.objects.filter(post_type=self.post_type)


# Создание представлений для новостей

class NewsCreate(PostCreate):
    post_type = 'NW'
    success_url = reverse_lazy('news_list')

    def form_valid(self, form):
        if Post.objects.filter(
            author=self.request.user.author,
            post_type="NW",
            created_at__date=date.today()
        ).count() >= 3:
            return redirect('news_list')
        return super().form_valid(form)


class NewsUpdate(PostUpdate):
    post_type = 'NW'
    success_url = reverse_lazy('news_list')


class NewsDelete(PostDelete):
    post_type = 'NW'
    success_url = reverse_lazy('news_list')


# Создание представлений для статей

class ArticleCreate(PostCreate):
    post_type = 'AR'
    success_url = reverse_lazy('article_list')


class ArticleUpdate(PostUpdate):
    post_type = 'AR'
    success_url = reverse_lazy('article_list')


class ArticleDelete(PostDelete):
    post_type = 'AR'
    success_url = reverse_lazy('article_list')
