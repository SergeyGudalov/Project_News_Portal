from django.urls import path
from .views import (
    NewsList,
    NewsDetail,
    NewsCreate,
    NewsUpdate,
    NewsDelete,
    NewsSearch,
    become_author,
    category_news,
    category_subscribe
)

urlpatterns = [
    path('', NewsList.as_view(), name='news_list'),
    path('search/', NewsSearch.as_view(), name='news_search'),
    path('create/', NewsCreate.as_view(), name='news_create'),
    path('<int:pk>/edit/', NewsUpdate.as_view(), name='news_edit'),
    path('<int:pk>/delete/', NewsDelete.as_view(), name='news_delete'),
    path('<int:pk>/', NewsDetail.as_view(), name='news_detail'),
    path('become-author/', become_author, name='become_author'),
    path('category/<int:pk>/', category_news, name='category_news'),
    path('category/<int:pk>/subscribe/', category_subscribe, name='category_subscribe'),

]
