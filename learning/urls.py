from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import TemplateView

from . import chat, courses, missions, timetable, views
from .english_course import COURSE as ENGLISH_COURSE
from .mathematics_course import COURSE as MATHEMATICS_COURSE

app_name = 'learning'

urlpatterns = [
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/login/', LoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('', views.home, name='home'),
    path('api/chat', chat.chat, name='chat'),
    path('missions/<slug:slug>/', missions.mission, name='mission'),
    path('science/', views.science, name='science'),
    path('english/', courses.course, {'curriculum': ENGLISH_COURSE}, name='english'),
    path('english/<slug:topic_id>/', courses.course, {'curriculum': ENGLISH_COURSE}, name='english_topic'),
    path('mathematics/', courses.course, {'curriculum': MATHEMATICS_COURSE}, name='mathematics'),
    path('mathematics/<slug:topic_id>/', courses.course, {'curriculum': MATHEMATICS_COURSE}, name='mathematics_topic'),
    path('daily-timetable/', timetable.daily_timetable, name='timetable'),
    path('daily-timetable/tasks/<int:task_id>/edit/', timetable.daily_timetable, name='edit_task'),
    path('daily-timetable/tasks/<int:task_id>/change/', timetable.change_task, name='change_task'),
    path('django/', TemplateView.as_view(template_name='learning/django.html'), name='django'),
    path('solar-system/', views.solar_system, name='solar_system'),
]
