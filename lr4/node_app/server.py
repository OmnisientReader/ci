from __future__ import annotations

import os
from http.server import BaseHTTPRequestHandler, HTTPServer

NODE_NAME = os.getenv("NODE_NAME", "Нода ?")
HOST = "0.0.0.0"
PORT = int(os.getenv("PORT", "8080"))

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{node_name}</title>
    <style>
        body {{
            margin: 0;
            min-height: 100vh;
            display: grid;
            place-items: center;
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #eff6ff, #dbeafe);
            color: #1e3a8a;
        }}
        .card {{
            text-align: center;
            padding: 48px 32px;
            background: white;
            border-radius: 24px;
            box-shadow: 0 14px 35px rgba(30, 58, 138, 0.15);
            width: min(90vw, 560px);
        }}
        h1 {{
            margin: 0 0 12px;
            font-size: clamp(2.2rem, 5vw, 4rem);
        }}
        p {{
            margin: 0;
            font-size: 1.1rem;
        }}
    </style>
</head>
<body>
    <section class="card">
        <h1>{node_name}</h1>
        <p>Ответ от контейнера с переменной окружения NODE_NAME</p>
    </section>
</body>
</html>"""


class NodeHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in {"/", "/index.html"}:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write("Not found".encode("utf-8"))
            return

        html = HTML_TEMPLATE.format(node_name=NODE_NAME).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(html)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), NodeHandler)
    print(f"Serving {NODE_NAME} on {HOST}:{PORT}")
    server.serve_forever()
