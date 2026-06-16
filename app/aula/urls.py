from django.urls import path
from . import views

app_name = 'aula'

urlpatterns = [
    path('', views.AulaListView.as_view(), name='list'),
    path('add/', views.AulaCreateView.as_view(), name='add'),
    path('edit/<int:pk>/', views.AulaUpdateView.as_view(), name='edit'),
    path('delete/<int:pk>/', views.AulaDeleteView.as_view(), name='delete'),
]
