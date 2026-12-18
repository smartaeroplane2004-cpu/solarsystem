from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import TemplateView

from . import calendar_export, chat, courses, finance, missions, notices, schedule, timetable, views
from .english_course import COURSE as ENGLISH_COURSE
from . import leaderboard
from .mathematics_course import COURSE as MATHEMATICS_COURSE

app_name = 'learning'

urlpatterns = [
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/login/', LoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('', views.home, name='home'),
    path('api/chat', chat.chat, name='chat'),
    path('leaderboard/', leaderboard.leaderboard, name='leaderboard'),
    path('leaderboard/join/', leaderboard.join, name='league_join'),
    path('leaderboard/leave/', leaderboard.leave, name='league_leave'),
    path('leaderboard/progress/', leaderboard.sync_progress, name='league_progress'),
    path('missions/<slug:slug>/', missions.mission, name='mission'),
    path('science/', views.science, name='science'),
    path('english/', courses.course, {'curriculum': ENGLISH_COURSE}, name='english'),
    path('english/<slug:topic_id>/', courses.course, {'curriculum': ENGLISH_COURSE}, name='english_topic'),
    path('mathematics/', courses.course, {'curriculum': MATHEMATICS_COURSE}, name='mathematics'),
    path('mathematics/<slug:topic_id>/', courses.course, {'curriculum': MATHEMATICS_COURSE}, name='mathematics_topic'),
    path('finance/', TemplateView.as_view(template_name='learning/finance.html', extra_context={
        'levels': finance.LEVELS, 'purposes': finance.PURPOSES,
    }), name='finance'),
    path('daily-timetable/', timetable.daily_timetable, name='timetable'),
    path('daily-timetable/tasks/<int:task_id>/edit/', timetable.daily_timetable, name='edit_task'),
    path('daily-timetable/tasks/<int:task_id>/change/', timetable.change_task, name='change_task'),
    path('notice-board/', notices.board, name='notices'),
    path('notice-board/<int:notice_id>/edit/', notices.board, name='edit_notice'),
    path('notice-board/<int:notice_id>/change/', notices.change_notice, name='change_notice'),
    path('calendar/', calendar_export.connect_calendar, name='calendar_connect'),
    path('public-calendar/', TemplateView.as_view(template_name='learning/public_calendar.html'), name='public_calendar'),
    path('piano/', TemplateView.as_view(template_name='learning/piano.html'), name='piano'),
    path('calendar/download.ics', calendar_export.download_calendar, name='calendar_download'),
    path('calendar/feed/<int:user_id>/<slug:key>/planner.ics', calendar_export.calendar_feed, name='calendar_feed'),
    path('schedule/', schedule.schedule, name='schedule'),
    path('schedule/google/connect/', schedule.connect, name='schedule_connect'),
    path('schedule/google/callback/', schedule.callback, name='schedule_callback'),
    path('schedule/google/disconnect/', schedule.disconnect, name='schedule_disconnect'),
    path('django/', TemplateView.as_view(template_name='learning/django.html'), name='django'),
    path('solar-system/', views.solar_system, name='solar_system'),
]
