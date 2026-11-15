from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

app_name = 'learning'

urlpatterns = [
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/login/', LoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('', views.home, name='home'),
    path('science/', views.science, name='science'),
    path('solar-system/', views.solar_system, name='solar_system'),
]
