from django.urls import path
from . import views

app_name = 'advisory'

urlpatterns = [
    path('', views.home, name='home'),
    path('crop/', views.crop_recommendation, name='crop'),
    path('fertilizer/', views.fertilizer_advisor, name='fertilizer'),
    path('pest/', views.pest_detection_view, name='pest'),
    path('weather/', views.weather_advice, name='weather'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('ai-explain/', views.ai_explain, name='ai_explain'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('advisory/admin/stats/', views.admin_stats, name='admin_stats'),
    path('advisory/admin/clear_demo/', views.clear_demo_data, name='clear_demo'),
    path('set-default-language/', views.set_default_language, name='set_default_language'),
]
