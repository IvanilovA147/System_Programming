

from typing import MutableMapping, Any, Callable, Awaitable


Scope = MutableMapping[str, Any]
Message = MutableMapping[str, Any]
Receive = Callable[[], Awaitable[Message]]
Send = Callable[[Message], Awaitable[None]]


total_connections = 0


async def handle_lifespan(scope: Scope, receive: Receive, send: Send) -> None:
    """
    Обробка lifespan подій (startup/shutdown)
    """
    while True:
        message = await receive()
        print(f"Lifespan message received: {message}")
        if message["type"] == "lifespan.startup":
            print("Server is starting up...")
            await send({"type": "lifespan.startup.complete"})
        elif message["type"] == "lifespan.shutdown":
            print("Server is shutting down...")
            await send({"type": "lifespan.shutdown.complete"})
            break


async def hello_endpoint(scope: Scope, receive: Receive, send: Send) -> None:
    response_start = {
        "type": "http.response.start",
        "status": 200,
        "headers": [
            [b"content-type", b"text/plain"],
        ],
    }
    await send(response_start)

    response_body = {
        "type": "http.response.body",
        "body": b"Hello, world!",
        "more_body": False,
    }
    await send(response_body)

async def goodbye_endpoint(scope: Scope, receive: Receive, send: Send) -> None:
    response_start = {
        "type": "http.response.start",
        "status": 200,
        "headers": [
            [b"content-type", b"text/plain"],
        ],
    }
    await send(response_start)

    response_body = {
        "type": "http.response.body",
        "body": b"Goodbye, world!",
        "more_body": False,
    }
    await send(response_body)

async def handle_http(scope: Scope, receive: Receive, send: Send) -> None:
    """
    Обробка HTTP-запитів і роутинг
    """
    while True:
        message = await receive()
        print(f"HTTP message received: {message}")

        if message["type"] == "http.disconnect":
            print("Client disconnected.")
            break

        if message["type"] == "http.request":
            path = scope.get("path", "/")
            method = scope.get("method", "GET")

            if path == "/hello" and method == "GET":
                await hello_endpoint(scope, receive, send)
            elif path == "/goodbye" and method == "GET":
                await goodbye_endpoint(scope, receive, send)
            else:

                response_start = {
                    "type": "http.response.start",
                    "status": 404,
                    "headers": [
                        [b"content-type", b"text/plain"],
                    ],
                }
                await send(response_start)
                response_body = {
                    "type": "http.response.body",
                    "body": b"Not Found",
                    "more_body": False,
                }
                await send(response_body)


async def app(scope: Scope, receive: Receive, send: Send) -> None:
    global total_connections
    total_connections += 1
    current_connection = total_connections
    print(f"Connection {current_connection}: Scope: {scope}")

    if scope["type"] == "lifespan":
        await handle_lifespan(scope, receive, send)
    elif scope["type"] == "http":
        await handle_http(scope, receive, send)

    print(f"Connection {current_connection}: Completed")


def main():
    import uvicorn

    uvicorn.run(
        "practical_work_2_asgi:app",
        host="127.0.0.1",
        port=5000,
        log_level="info",
        use_colors=False,
    )


if __name__ == "__main__":
    main()
