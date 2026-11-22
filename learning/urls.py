from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import TemplateView

from . import views

app_name = 'learning'

urlpatterns = [
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/login/', LoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('', views.home, name='home'),
    path('science/', views.science, name='science'),
    path('django/', TemplateView.as_view(template_name='learning/django.html'), name='django'),
    path('solar-system/', views.solar_system, name='solar_system'),
]
