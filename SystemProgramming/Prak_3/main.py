#pip install starlette uvicorn
#pip install httpx



from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
import json
import asyncio
import os


books = {}
current_id = 0
DATA_FILE = "books.json"



def save_to_json(): #зберігання словник Книжки до файлику
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=4)


def load_from_json(): #завантажує книги з Json у словник
    global books, current_id
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            books = json.load(f)
        if books:
            current_id = max(int(k) for k in books.keys())



async def startup(): #творюємо книги
    global current_id
    load_from_json()

    if not books:
        books.clear()
        current_id = 0

        sample_books = [
            {"title": "1984", "author": "George Orwell"},
            {"title": "Brave New World", "author": "Aldous Huxley"},
        ]
        for b in sample_books:
            current_id += 1
            books[str(current_id)] = {"id": current_id, **b}
        save_to_json()




#список усіх книг
async def list_books(request):
    data = list(books.values())
    return JSONResponse({"books": data, "total": len(data)})


# деталі книги
async def get_book(request):
    book_id = request.path_params["book_id"]
    book = books.get(str(book_id))
    if book:
        return JSONResponse(book)
    return JSONResponse({"error": "Book not found"}, status_code=404)


#створення книги
async def create_book(request):
    global current_id
    data = await request.json()
    title = data.get("title")
    author = data.get("author")

    if not title or not author:
        return JSONResponse({"error": "Invalid data"}, status_code=400)

    current_id += 1
    new_book = {"id": current_id, "title": title, "author": author}
    books[str(current_id)] = new_book
    save_to_json()
    return JSONResponse(new_book, status_code=201)


# оновлення книги
async def update_book(request):
    book_id = request.path_params["book_id"]
    if str(book_id) not in books:
        return JSONResponse({"error": "Book not found"}, status_code=404)

    data = await request.json()
    title = data.get("title")
    author = data.get("author")

    books[str(book_id)] = {"id": int(book_id), "title": title, "author": author}
    save_to_json()
    return JSONResponse(books[str(book_id)], status_code=200)


#видалення книги
async def delete_book(request):
    book_id = request.path_params["book_id"]
    if str(book_id) not in books:
        return JSONResponse({"error": "Book not found"}, status_code=404)

    del books[str(book_id)]
    save_to_json()
    return JSONResponse({"message": "Book deleted"}, status_code=200)



routes = [
    Route("/books", list_books, methods=["GET"]),
    Route("/books/{book_id:int}", get_book, methods=["GET"]),
    Route("/books", create_book, methods=["POST"]),
    Route("/books/{book_id:int}", update_book, methods=["PUT"]),
    Route("/books/{book_id:int}", delete_book, methods=["DELETE"]),
]


app = Starlette(
    debug=True,
    routes=routes,
    on_startup=[startup],
)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)


