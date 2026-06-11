from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('AlphaBoard.urls')),  # 🔥 Hamara frontend yahan link ho gaya
]