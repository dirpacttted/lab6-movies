import pytest
from fastapi.testclient import TestClient
from app import app, movies_db
import app as app_module

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_db():
    movies_db.clear()
    app_module.movie_id_counter = 1
    yield

def test_add_movie():
    response = client.post("/movies/", json={
        "id": 0, "title": "Inception", "year": 2010, "genre": "Sci-Fi", "rating": 8.8
    })
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Inception"

def test_get_movies_empty():
    response = client.get("/movies/")
    assert response.status_code == 200
    assert response.json() == []

def test_get_movies_list():
    client.post("/movies/", json={"id": 0, "title": "Inception", "year": 2010, "genre": "Sci-Fi", "rating": 8.8})
    client.post("/movies/", json={"id": 0, "title": "Titanic", "year": 1997, "genre": "Drama", "rating": 7.9})
    response = client.get("/movies/")
    assert response.status_code == 200
    assert len(response.json()) == 2

def test_filter_by_genre():
    client.post("/movies/", json={"id": 0, "title": "Inception", "year": 2010, "genre": "Sci-Fi", "rating": 8.8})
    client.post("/movies/", json={"id": 0, "title": "Titanic", "year": 1997, "genre": "Drama", "rating": 7.9})
    response = client.get("/movies/?genre=Sci-Fi")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Inception"

def test_filter_by_min_rating():
    client.post("/movies/", json={"id": 0, "title": "Inception", "year": 2010, "genre": "Sci-Fi", "rating": 8.8})
    client.post("/movies/", json={"id": 0, "title": "Titanic", "year": 1997, "genre": "Drama", "rating": 7.9})
    response = client.get("/movies/?min_rating=8.5")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Inception"

def test_get_movie_by_id():
    client.post("/movies/", json={"id": 0, "title": "Inception", "year": 2010, "genre": "Sci-Fi", "rating": 8.8})
    response = client.get("/movies/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Inception"

def test_get_movie_not_found():
    response = client.get("/movies/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Movie not found"

def test_delete_movie():
    client.post("/movies/", json={"id": 0, "title": "Inception", "year": 2010, "genre": "Sci-Fi", "rating": 8.8})
    response = client.delete("/movies/1")
    assert response.status_code == 200
    assert response.json()["message"] == "Movie deleted"
    assert client.get("/movies/").json() == []

def test_delete_movie_not_found():
    response = client.delete("/movies/999")
    assert response.status_code == 404

def test_add_movie_validation():
    response = client.post("/movies/", json={
        "id": 0, "title": "Bad", "year": "not_a_number", "genre": "Drama", "rating": 5.0
    })
    assert response.status_code == 422