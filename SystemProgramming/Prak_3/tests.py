from starlette.testclient import TestClient
from starlette import status
from main import app
import os
import json

class TestBookEndpoints:
    def test_list_books(self):
        with TestClient(app) as client:
            response = client.get("/books")
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "books" in data
            assert "total" in data

    def test_create_book(self):
        with TestClient(app) as client:
            response = client.post("/books", json={"title": "New Book", "author": "Author X"})
            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert data["title"] == "New Book"
            assert data["author"] == "Author X"

    def test_get_book(self):
        with TestClient(app) as client:
            response = client.get("/books/1")
            if response.status_code == 200:
                data = response.json()
                assert "id" in data
                assert "title" in data
                assert "author" in data
            else:
                assert response.status_code == 404

    def test_update_book(self):
        with TestClient(app) as client:
            response = client.put("/books/1", json={"title": "Updated", "author": "Someone"})
            if response.status_code == 200:
                data = response.json()
                assert data["title"] == "Updated"
            else:
                assert response.status_code == 404

    def test_delete_book(self):
        with TestClient(app) as client:
            response = client.delete("/books/1")
            assert response.status_code in (200, 404)

    def test_json_file_saved(self):
        with TestClient(app):
            assert os.path.exists("books.json")
            with open("books.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                assert isinstance(data, dict)
