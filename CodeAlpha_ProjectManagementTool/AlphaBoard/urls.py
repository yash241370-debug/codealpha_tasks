from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.project_board, name='board'),
    path('login/', auth_views.LoginView.as_view(template_name='AlphaBoard/login.html'), name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('update/<int:task_id>/<str:new_status>/', views.update_task_status, name='update_status'),
    path('task/<int:task_id>/', views.task_detail, name='task_detail'), # 🔥 Naya path for comments
    path('register/', views.register, name='register'),
    path('history/', views.task_history, name='task_history'),
    path('delete_comment/<int:comment_id>/', views.delete_comment, name='delete_comment'),
    path('profile/', views.user_profile, name='profile'),
]