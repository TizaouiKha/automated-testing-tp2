import pytest

from core.tests.fixtures import user_bob, user_company


# --- theater tests ---

@pytest.mark.django_db
def test_create_theater(user_company):
    # Given
    theater_payload = {
        "name": "UGC Ciné Cité Les Halles",
        "address": "7 Place de la Rotonde, 75001 Paris",
        "provider": "ugc",
    }

    # When
    response = user_company.client.post(
        "/core/theater/create/",
        theater_payload,
        content_type="application/json",
    )

    # Then
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "UGC Ciné Cité Les Halles"
    assert data["address"] == "7 Place de la Rotonde, 75001 Paris"
    assert data["id"] is not None


@pytest.mark.django_db
def test_create_theater__not_company(user_bob):
    # Given a normal user (not a company)
    theater_payload = {
        "name": "MK2 Gambetta",
        "address": "6 rue Gambetta, 75020 Paris",
        "provider": "mk2",
    }

    # When
    response = user_bob.client.post(
        "/core/theater/create/",
        theater_payload,
        content_type="application/json",
    )

    # Then
    assert response.status_code == 403


# --- session tests ---

@pytest.mark.django_db
def test_create_session(user_company):
    # Given a company user who owns a theater
    theater_response = user_company.client.post(
        "/core/theater/create/",
        {"name": "UGC Ciné Cité", "address": "Paris", "provider": "ugc"},
        content_type="application/json",
    )
    theater_id = theater_response.json()["id"]

    session_payload = {
        "movie_name": "Inception",
        "date": "2026-06-01 20:00:00",
        "theater_id": theater_id,
    }

    # When
    response = user_company.client.post(
        "/core/session/create/",
        session_payload,
        content_type="application/json",
    )

    # Then
    assert response.status_code == 201
    data = response.json()
    assert data["movie_name"] == "Inception"
    assert data["date"] == "2026-06-01 20:00:00"
    assert data["theater_id"] == theater_id
    assert data["id"] is not None


@pytest.mark.django_db
def test_cancel_session(user_company):
    # Given a company user who owns a theater with a session
    theater_response = user_company.client.post(
        "/core/theater/create/",
        {"name": "UGC Ciné Cité", "address": "Paris", "provider": "ugc"},
        content_type="application/json",
    )
    theater_id = theater_response.json()["id"]

    session_response = user_company.client.post(
        "/core/session/create/",
        {"movie_name": "Inception", "date": "2026-06-01 20:00:00", "theater_id": theater_id},
        content_type="application/json",
    )
    session_id = session_response.json()["id"]

    # When
    response = user_company.client.delete(
        f"/core/session/{session_id}/cancel/",
    )

    # Then
    assert response.status_code == 200
    assert response.json()["success"] is True


@pytest.mark.django_db
def test_cancel_session__not_owner(user_company, db):
    from django.contrib.auth.models import User
    from django.test import Client
    from core import models

    # Given a session belonging to user_company's theater
    theater_response = user_company.client.post(
        "/core/theater/create/",
        {"name": "UGC Ciné Cité", "address": "Paris", "provider": "ugc"},
        content_type="application/json",
    )
    theater_id = theater_response.json()["id"]

    session_response = user_company.client.post(
        "/core/session/create/",
        {"movie_name": "Inception", "date": "2026-06-01 20:00:00", "theater_id": theater_id},
        content_type="application/json",
    )
    session_id = session_response.json()["id"]

    # And a different company user
    other_user = User.objects.create_user(username="gaumont", email="g@g.com", password="pass")
    models.BookUser.objects.create(user=other_user, is_company=True)
    other_client = Client()
    other_client.force_login(other_user)

    # When the other company tries to cancel
    response = other_client.delete(f"/core/session/{session_id}/cancel/")

    # Then
    assert response.status_code == 403
