import pytest

from core.tests.fixtures import user_company


@pytest.mark.django_db
def test_create_theater(user_company):
    # Given
    theater_payload = {
        "name": "UGC Ciné Cité Les Halles",
        "address": "7 Place de la Rotonde, 75001 Paris",
    }

    # When
    response = user_company.client.post(
        "/core/theater/create/",
        theater_payload,
        content_type="application/json",
    )

    # Then
    assert response.status_code == 201
    created_theater = response.json()

    assert created_theater["name"] == "UGC Ciné Cité Les Halles"
    assert created_theater["address"] == "7 Place de la Rotonde, 75001 Paris"
    assert created_theater["id"] is not None
