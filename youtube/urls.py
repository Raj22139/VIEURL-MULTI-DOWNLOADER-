# from django.urls import path
# from . import views

# urlpatterns = [
#     path("", views.index, name="youtube_downloader"),
    


# ]
from django.urls import path
from . import views

urlpatterns = [
    # Main downloader page
    path("", views.index, name="index"),
    path("", views.index, name="youtube_downloader"),  # Keep your existing name too
    
    # Additional pages
    path("about/", views.about, name="about"),
    path("feedback/", views.feedback, name="feedback"),
]
    
    # API endpoints for multi-step download process
#     path("fetch-qualities/", views.fetch_qualities, name="fetch_qualities"),
#     path("download-video/", views.download_video, name="download_video"),
# ]
# urls.py
urlpatterns += [
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
    path('terms/', views.terms, name='terms'),
    path('disclaimer/', views.disclaimer, name='disclaimer'),
]