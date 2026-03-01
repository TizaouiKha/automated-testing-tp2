from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.shortcuts import render
from django.http import JsonResponse
import json

from core import models
from external_apis import router


def create_user(request):
    if request.method == "POST":
        data = json.loads(request.body)

        if not data.get("email"):
            return JsonResponse({"error": "Email required"}, status=400)

        # For authentification, using Django's built-in User
        user = models.User.objects.create_user(
            username=data['name'],
            email=data['email'],
            password=data['password']
        )
        user.save()

        # Creating our BookUser model, saving what we want to know on user
        book_user = models.BookUser(user=user, is_company=data.get("is_company", False))
        book_user.save()

        return JsonResponse({
            "username": book_user.name,
            "email": book_user.email,
            "id": book_user.id,
            "is_company": book_user.is_company,
        }, status=201)


def get_user(request):
    user_id = request.GET.get('id')
    if not user_id:
        return JsonResponse({'error': 'id required'}, status=400)
    try:
        user = models.BookUser.objects.get(pk=user_id)
        return JsonResponse({
            "username": user.name,
            "email": user.email,
            "id": user.id,
            "is_company": user.is_company,
        })
    except models.BookUser.DoesNotExist:
        return JsonResponse({'error': 'not found'}, status=404)


def get_my_profile(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated to see your profile"},
            status=403,
        )

    # From Django's built-in User to our BookUser
    user = request.user.bookuser

    return JsonResponse({
        "username": user.name,
        "email": user.email,
        "id": user.id,
    })


def login_view(request):
    data = json.loads(request.body)
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return JsonResponse(
            {"detail": "Username and password are required."}, status=400
        )

    user = authenticate(request, username=username, password=password)

    if user is not None:
        login(request, user)
        return JsonResponse({"message": "Login successful"})
    else:
        return JsonResponse({"detail": "Invalid credentials"}, status=401)


def create_theater(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=403)

    if request.method == "POST":
        data = json.loads(request.body)

        book_user = request.user.bookuser
        if not book_user.is_company:
            return JsonResponse({"error": "Only company users can create theaters"}, status=403)

        theater = models.Theater(
            name=data["name"],
            address=data["address"],
            owner=book_user,
            provider=data.get("provider", "mk2"),
        )
        theater.save()

        return JsonResponse({
            "id": theater.id,
            "name": theater.name,
            "address": theater.address,
            "provider": theater.provider,
        }, status=201)


def create_session(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=403)

    if request.method == "POST":
        data = json.loads(request.body)

        book_user = request.user.bookuser
        if not book_user.is_company:
            return JsonResponse({"error": "Only company users can create sessions"}, status=403)

        try:
            theater = models.Theater.objects.get(pk=data["theater_id"])
        except models.Theater.DoesNotExist:
            return JsonResponse({"error": "Theater not found"}, status=404)

        if theater.owner != book_user:
            return JsonResponse({"error": "You do not own this theater"}, status=403)

        session = models.Session(
            movie_name=data["movie_name"],
            date=data["date"],
            theater=theater,
        )
        session.save()

        return JsonResponse({
            "id": session.id,
            "movie_name": session.movie_name,
            "date": session.date,
            "theater_id": session.theater.id,
        }, status=201)


def cancel_session(request, session_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=403)

    try:
        session = models.Session.objects.get(pk=session_id)
    except models.Session.DoesNotExist:
        return JsonResponse({"error": "Session not found"}, status=404)

    book_user = request.user.bookuser
    if session.theater.owner != book_user:
        return JsonResponse({"error": "You do not own this theater"}, status=403)

    session.delete()
    return JsonResponse({"success": True})


def list_movies(request):
    movie_names = (
        models.Session.objects
        .values_list("movie_name", flat=True)
        .distinct()
    )
    return JsonResponse({"movies": list(movie_names)})


def get_movie_sessions(request):
    movie_name = request.GET.get("movie")
    if not movie_name:
        return JsonResponse({"error": "movie parameter required"}, status=400)

    sessions = models.Session.objects.filter(movie_name=movie_name).select_related("theater")
    result = [
        {
            "session_id": s.id,
            "date": s.date,
            "theater": {
                "id": s.theater.id,
                "name": s.theater.name,
                "address": s.theater.address,
            },
        }
        for s in sessions
    ]
    return JsonResponse({"sessions": result})


def book_movie(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Must be authenticated to book a seat"},
            status=403,
        )

    if request.method == "POST":
        data = json.loads(request.body)

        try:
            session = models.Session.objects.get(pk=data["session_id"])
        except models.Session.DoesNotExist:
            return JsonResponse({"error": "Session not found"}, status=404)

        result = router.book_seat(
            theater=session.theater,
            movie_name=session.movie_name,
            date=session.date,
        )

        booking = models.Booking(user=request.user.bookuser, session=session)
        booking.save()

        return JsonResponse({**result, "booking_id": booking.id})


def cancel_booking(request, booking_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=403)

    try:
        booking = models.Booking.objects.get(pk=booking_id)
    except models.Booking.DoesNotExist:
        return JsonResponse({"error": "Booking not found"}, status=404)

    if booking.user != request.user.bookuser:
        return JsonResponse({"error": "You did not make this booking"}, status=403)

    booking.delete()
    return JsonResponse({"success": True})
