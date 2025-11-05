from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import InterviewSessionViewSet

router = DefaultRouter()
router.register(r'interviews', InterviewSessionViewSet, basename='interviews')

urlpatterns = [
    path('', include(router.urls)),
]


