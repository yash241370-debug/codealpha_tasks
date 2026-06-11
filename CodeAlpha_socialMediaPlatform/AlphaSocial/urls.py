# AlphaSocial/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.social_feed, name='social_feed'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('verify-otp/', views.verify_social_otp, name='verify_social_otp'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'), # 🔥
    path('reset-password-confirm/', views.reset_password_confirm_view, name='reset_password_confirm'), # 🔥
    path('delete-account/', views.delete_account_view, name='delete_account'), # 🔥
    path('logout/', views.logout_view, name='logout'),
    path('post/<int:pk>/like/', views.like_post, name='like_post'),
    path('post/<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('profile/<str:username>/', views.user_profile, name='user_profile'),
    path('profile/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),
    path('system-analytics-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
]