"""Serve the local homepage and persist per-report dismissals for the next static release."""
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
RESULT = re.compile(r"<!--home-result ([a-z0-9-]+)-->(.*?)<!--end-home-result-->", re.S)


class Homepage(BaseHTTPRequestHandler):
    def reply(self, status, content=b""):
        # Keep shared state visible on the next navigation, including browser refresh.
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(content)

    def do_GET(self):
        # Read the latest atomically published build on every request.
        if urlsplit(self.path).path not in ("/", "/index.html"):
            return self.reply(HTTPStatus.NOT_FOUND)
        source = self.server.index.read_text()

        def visible(match):
            # Only the writable preview supplies the shared checkbox.
            report_id, article = match.groups()
            if (self.server.hidden / report_id).exists():
                return ""
            control = (f'<label><input type="checkbox" data-hide-result="{report_id}"> '
                       '对所有人隐藏此结果</label><span role="alert"></span>')
            return article.replace("<!--home-hide-control-->", control)

        self.reply(HTTPStatus.OK, RESULT.sub(visible, source).encode())

    do_HEAD = do_GET

    def do_POST(self):
        # Accept same-origin UI requests for published homepage cards only.
        match = re.fullmatch(r"/api/home-results/([a-z0-9-]+)/hide", self.path)
        if not match or self.headers.get("X-Home-Result") != "hide":
            return self.reply(HTTPStatus.BAD_REQUEST)
        report_id = match.group(1)
        marker = self.server.hidden / report_id
        if not marker.exists() and report_id not in {m[1] for m in RESULT.finditer(self.server.index.read_text())}:
            return self.reply(HTTPStatus.NOT_FOUND)
        # A separate empty marker per report makes retries and concurrent writes idempotent.
        try:
            marker.touch(exist_ok=True)
        except OSError as error:
            self.log_error("Cannot save dismissal for %s: %s", report_id, error)
            return self.reply(HTTPStatus.SERVICE_UNAVAILABLE)
        self.reply(HTTPStatus.NO_CONTENT)


def serve(index, hidden, address):
    # The marker directory is the service's only writable bind mount.
    with ThreadingHTTPServer(address, Homepage) as server:
        server.index = index
        server.hidden = hidden
        server.serve_forever()


if __name__ == "__main__":
    serve(ROOT / "_preview/index.html", ROOT / "content/home-hidden", ("0.0.0.0", 8080))
