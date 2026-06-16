from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('super_admin/', views.SuperAdminDashboard.as_view(), name='super_admin'),
    path('decano/', views.DecanoDashboard.as_view(), name='decano'),
    path('secretaria/', views.SecretariaDashboard.as_view(), name='secretaria'),
]
