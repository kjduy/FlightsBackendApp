from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth import logout

@api_view(["GET"])
def current_user(request):
    if request.user.is_authenticated:
        return Response({
            "username": request.user.username,
            "is_admin": request.user.is_superuser,
            "is_operator": request.user.is_staff and not request.user.is_superuser
        })

    return Response({
        "username": None,
        "is_admin": False,
        "is_operator": False
    })

@api_view(["POST"])
def logout_user(request):
    logout(request)
    return Response({"success": True})
