from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from deploy.home import Homepage


def request(address, method, path):
    # Use independent clients to verify shared state and concurrent dismissals.
    client = HTTPConnection(*address, timeout=5)
    client.request(method, path, headers={"X-Home-Result": "hide"})
    response = client.getresponse()
    result = response.status, response.read().decode()
    client.close()
    return result


def test_global_dismissals(tmp_path: Path):
    # Publish two cards and an ordinary report link outside the replaceable cards.
    index = tmp_path / "index.html"
    markers = tmp_path / "markers"
    markers.mkdir()
    def card(report_id):
        return f"<!--home-result {report_id}--><article>{report_id}<!--home-hide-control--></article><!--end-home-result-->"
    index.write_text(card("one") + card("two") + '<a href="/reports/">目录</a>')
    for generation in range(2):
        # Restart the server on the same marker directory and publish a new report ID.
        with ThreadingHTTPServer(("127.0.0.1", 0), Homepage) as server:
            server.hidden, server.index = markers, index
            worker = Thread(target=server.serve_forever)
            worker.start()
            try:
                address = server.server_address
                status, html = request(address, "GET", "/index.html")
                assert status == 200 and 'href="/reports/"' in html
                if generation:
                    assert 'data-hide-result="new"' in html and 'data-hide-result="one"' not in html
                    assert 'data-hide-result="two"' not in html
                    continue
                assert html.count('type="checkbox"') == 2
                with ThreadPoolExecutor(3) as pool:
                    replies = list(pool.map(lambda rid: request(address, "POST", f"/api/home-results/{rid}/hide"), ("one", "two", "one")))
                assert replies == [(204, "")] * 3
                assert request(address, "POST", "/api/home-results/unknown/hide")[0] == 404
                assert request(address, "GET", "/")[1] == '<a href="/reports/">目录</a>'
                index.write_text(index.read_text() + card("new"))
            finally:
                server.shutdown()
                worker.join()
