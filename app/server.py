import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from app.cart import total


items = [
    {"id": 1, "name": "Canvas Weekender", "price": 128.0, "qty": 1},
    {"id": 2, "name": "Everyday Tee", "price": 32.0, "qty": 2},
    {"id": 3, "name": "Ceramic Travel Mug", "price": 24.0, "qty": 1},
]
next_id = 4


class RequestError(ValueError):
    pass


def payload_for_item(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("name"), str):
        raise RequestError("Name is required.")
    name = payload["name"].strip()
    try:
        price = float(payload["price"])
        qty = int(payload["qty"])
    except (KeyError, TypeError, ValueError):
        raise RequestError("Price and quantity must be valid numbers.")
    if not name or price < 0 or qty < 1:
        raise RequestError("Enter a name, a non-negative price, and a quantity of at least 1.")
    return {"name": name, "price": round(price, 2), "qty": qty}


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            return json.loads(self.rfile.read(length))
        except (ValueError, json.JSONDecodeError):
            raise RequestError("Request body must be valid JSON.")

    def do_GET(self):
        route = urlparse(self.path).path
        if route == "/api/items":
            self.send_json(200, {"items": items})
        elif route == "/api/summary":
            self.send_json(200, {"subtotal": total(items), "item_count": sum(item["qty"] for item in items)})
        elif route == "/" or route == "/index.html":
            self.serve_file("web/index.html", "text/html; charset=utf-8")
        elif route == "/styles.css":
            self.serve_file("web/styles.css", "text/css; charset=utf-8")
        elif route == "/app.js":
            self.serve_file("web/app.js", "text/javascript; charset=utf-8")
        else:
            self.send_json(404, {"error": "Not found."})

    def do_POST(self):
        global next_id
        if urlparse(self.path).path != "/api/items":
            self.send_json(404, {"error": "Not found."})
            return
        try:
            item = payload_for_item(self.read_json())
        except RequestError as error:
            self.send_json(400, {"error": str(error)})
            return
        item["id"] = next_id
        next_id += 1
        items.append(item)
        self.send_json(201, item)

    def do_PUT(self):
        item_id = self.item_id()
        if item_id is None:
            return
        existing = next((item for item in items if item["id"] == item_id), None)
        if existing is None:
            self.send_json(404, {"error": "Item not found."})
            return
        try:
            updated = payload_for_item(self.read_json())
        except RequestError as error:
            self.send_json(400, {"error": str(error)})
            return
        existing.update(updated)
        self.send_json(200, existing)

    def do_DELETE(self):
        item_id = self.item_id()
        if item_id is None:
            return
        for index, item in enumerate(items):
            if item["id"] == item_id:
                self.send_json(200, items.pop(index))
                return
        self.send_json(404, {"error": "Item not found."})

    def item_id(self):
        try:
            parts = urlparse(self.path).path.rstrip("/").split("/")
            if len(parts) != 4 or parts[:3] != ["", "api", "items"]:
                raise ValueError
            return int(parts[3])
        except ValueError:
            self.send_json(404, {"error": "Not found."})
            return None

    def serve_file(self, relative_path, content_type):
        path = Path(__file__).parent / relative_path
        try:
            body = path.read_bytes()
        except FileNotFoundError:
            self.send_json(404, {"error": "Not found."})
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


def run():
    port = int(os.environ.get("PORT", "3000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Cart workspace listening on http://0.0.0.0:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
