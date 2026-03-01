import pytest

from core.tests.fixtures import user_bob, user_company


@pytest.mark.django_db
def test_create_user(client):
    # Given
    user_payload = {
        "name": "Bob",
        "email": "bob@example.com",
	"password": "I_am_Bob",
    }

    # When
    response = client.post(
        "/core/user/create/",
        user_payload,
        content_type="application/json",
    )
    
    # Then
    assert response.status_code == 201
    created_user = response.json()
    
    assert created_user["username"] == "Bob"
    assert created_user["email"] == "bob@example.com"
    assert created_user["id"] is not None
    
    # Verification: Is it in base
    response = client.get(
        f"/core/user/get/?id={created_user['id']}",
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": created_user["id"],
        "username": "Bob",
        "email": "bob@example.com",
        "is_company": False,
    }

@pytest.mark.django_db
def test_get_my_profile__authenticated(user_bob):
    # Given

    # When
    response = user_bob.client.get("/core/user/my_profile/")

    # Then
    assert response.status_code == 200
    assert response.json()["id"] == user_bob.id


@pytest.mark.django_db
def test_get_my_profile__unauthenticated(client):
    # Given

    # When
    response = client.get("/core/user/my_profile/")

    # Then
    assert response.status_code == 403


@pytest.mark.django_db
def test_create_user__company_case(client):
    # Given
    user_payload = {
        "name": "UGC",
        "email": "ugc@ugc.com",
	    "password": "I_am_Bob",
        "is_company": True,
    }

    # When
    response = client.post(
        "/core/user/create/",
        user_payload,
        content_type="application/json",
    )
    created_user = response.json()
    response = client.get(
        f"/core/user/get/?id={created_user['id']}",
    )
    
    # Then
    assert response.status_code == 200
    assert response.json() == {
        "id": created_user["id"],
        "username": "UGC",
        "email": "ugc@ugc.com",
        "is_company": True
    }


@pytest.mark.django_db
def test_list_movies(user_company, client):
    # Given two sessions declared by the theater owner
    theater_response = user_company.client.post(
        "/core/theater/create/",
        {"name": "UGC Ciné Cité", "address": "Paris", "provider": "ugc"},
        content_type="application/json",
    )
    theater_id = theater_response.json()["id"]

    user_company.client.post(
        "/core/session/create/",
        {"movie_name": "Inception", "date": "2026-06-01 20:00:00", "theater_id": theater_id},
        content_type="application/json",
    )
    user_company.client.post(
        "/core/session/create/",
        {"movie_name": "The Dark Knight", "date": "2026-06-02 18:00:00", "theater_id": theater_id},
        content_type="application/json",
    )

    # When a user asks for the list of movies
    response = client.get("/core/movies/")

    # Then he receives the distinct movie titles
    assert response.status_code == 200
    movies = response.json()["movies"]
    assert "Inception" in movies
    assert "The Dark Knight" in movies


@pytest.mark.django_db
def test_get_movie_sessions(user_company, client):
    # Given "Inception" is playing in two different theaters
    theater1_response = user_company.client.post(
        "/core/theater/create/",
        {"name": "UGC Ciné Cité", "address": "7 Place de la Rotonde, 75001 Paris", "provider": "ugc"},
        content_type="application/json",
    )
    theater2_response = user_company.client.post(
        "/core/theater/create/",
        {"name": "MK2 Gambetta", "address": "6 rue Gambetta, 75020 Paris", "provider": "mk2"},
        content_type="application/json",
    )

    user_company.client.post(
        "/core/session/create/",
        {"movie_name": "Inception", "date": "2026-06-01 20:00:00", "theater_id": theater1_response.json()["id"]},
        content_type="application/json",
    )
    user_company.client.post(
        "/core/session/create/",
        {"movie_name": "Inception", "date": "2026-06-01 22:00:00", "theater_id": theater2_response.json()["id"]},
        content_type="application/json",
    )

    # When a user asks for sessions of "Inception"
    response = client.get("/core/movies/sessions/?movie=Inception")

    # Then he receives both theaters with their address and dates
    assert response.status_code == 200
    sessions = response.json()["sessions"]
    assert len(sessions) == 2
    theater_names = [s["theater"]["name"] for s in sessions]
    assert "UGC Ciné Cité" in theater_names
    assert "MK2 Gambetta" in theater_names