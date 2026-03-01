import pytest
from unittest.mock import patch

from core.tests.fixtures import user_bob, user_company


def _create_session(company_client, provider, theater_name, movie_name, date):
    """Create a theater + session and return the session id."""
    theater_response = company_client.post(
        "/core/theater/create/",
        {"name": theater_name, "address": "Paris", "provider": provider},
        content_type="application/json",
    )
    theater_id = theater_response.json()["id"]

    session_response = company_client.post(
        "/core/session/create/",
        {"movie_name": movie_name, "date": date, "theater_id": theater_id},
        content_type="application/json",
    )
    return session_response.json()["id"]


@pytest.mark.django_db
@patch("external_apis.mk2.book_seat")
def test_book_movie__mk2(mock_book_seat, user_bob, user_company):
    # Given an MK2 session
    mock_book_seat.return_value = {"success": True}
    session_id = _create_session(
        user_company.client, "mk2", "MK2 Gambetta", "Big Fight!", "2026-12-31 22:00:00"
    )

    # When Bob books it
    response = user_bob.client.post(
        "/core/book_movie/",
        {"session_id": session_id},
        content_type="application/json",
    )

    # Then MK2's API is called with its expected signature
    assert response.status_code == 200
    mock_book_seat.assert_called_once_with(
        theater_name="MK2 Gambetta",
        movie_name="Big Fight!",
        date="2026-12-31 22:00:00",
    )


@pytest.mark.django_db
@patch("external_apis.ugc.reserve")
def test_book_movie__ugc(mock_reserve, user_bob, user_company):
    # Given a UGC session
    mock_reserve.return_value = {"status": "confirmed"}
    session_id = _create_session(
        user_company.client, "ugc", "UGC Ciné Cité", "Inception", "2026-06-01 20:00:00"
    )

    # When Bob books it
    response = user_bob.client.post(
        "/core/book_movie/",
        {"session_id": session_id},
        content_type="application/json",
    )

    # Then UGC's API is called with its own parameter names
    assert response.status_code == 200
    mock_reserve.assert_called_once_with(
        cinema_name="UGC Ciné Cité",
        film="Inception",
        horaire="2026-06-01 20:00:00",
    )


@pytest.mark.django_db
@patch("external_apis.gaumont.create_reservation")
def test_book_movie__gaumont(mock_create_reservation, user_bob, user_company):
    # Given a Gaumont session
    mock_create_reservation.return_value = {"booking_id": 42, "confirmed": True}
    session_id = _create_session(
        user_company.client, "gaumont", "Gaumont Opéra", "The Dark Knight", "2026-07-14 21:00:00"
    )

    # When Bob books it
    response = user_bob.client.post(
        "/core/book_movie/",
        {"session_id": session_id},
        content_type="application/json",
    )

    # Then Gaumont's API is called with its dict-based signature
    assert response.status_code == 200
    mock_create_reservation.assert_called_once_with({
        "theater": "Gaumont Opéra",
        "movie": "The Dark Knight",
        "date": "2026-07-14 21:00:00",
    })


@pytest.mark.django_db
def test_book_movie__unauthenticated(client):
    # Given an unauthenticated user
    # When they try to book
    response = client.post(
        "/core/book_movie/",
        {"session_id": 1},
        content_type="application/json",
    )

    # Then they get a 403
    assert response.status_code == 403


@pytest.mark.django_db
@patch("external_apis.ugc.reserve")
def test_cancel_booking(mock_reserve, user_bob, user_company):
    # Given Bob has booked a session
    mock_reserve.return_value = {"status": "confirmed"}
    session_id = _create_session(
        user_company.client, "ugc", "UGC Ciné Cité", "Inception", "2026-06-01 20:00:00"
    )

    book_response = user_bob.client.post(
        "/core/book_movie/",
        {"session_id": session_id},
        content_type="application/json",
    )
    booking_id = book_response.json()["booking_id"]

    # When Bob cancels the booking
    response = user_bob.client.delete(f"/core/booking/{booking_id}/cancel/")

    # Then the booking no longer exists
    assert response.status_code == 200
    assert response.json()["success"] is True
