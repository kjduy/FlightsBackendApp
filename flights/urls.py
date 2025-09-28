from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DestinationAdminViewSet,
    DestinationViewSet,
    FlightRequestViewSet,
    cached_destinations,
    current_user,
    logout_user,
)

router = DefaultRouter()
router.register(r"destinations", DestinationViewSet, basename="destinations")
router.register(r"admin-destinations", DestinationAdminViewSet, basename="admin-destinations")
router.register(r"flight-requests", FlightRequestViewSet, basename="flight-requests")

urlpatterns = [
    path("", include(router.urls)),

    path("current-user/", current_user, name="current-user"),

    path("logout/", logout_user, name="logout"),

    path("destinations-cached/", cached_destinations, name="destinations-cached"),
]
