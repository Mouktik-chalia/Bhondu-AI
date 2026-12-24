# ruff: noqa
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from http.server import ThreadingHTTPServer
from bhondu_ai.data.portal import PortalHandler, PortalStore

def test_browser_routes_login_submit_and_xss_escape():
    with TemporaryDirectory() as tmp:
        PortalHandler.store = PortalStore(Path(tmp)); PortalHandler.store.add_user("c1", "pw", "contributor")
        server = ThreadingHTTPServer(("127.0.0.1", 0), PortalHandler); Thread(target=server.serve_forever, daemon=True).start(); conn = HTTPConnection("127.0.0.1", server.server_port)
        conn.request("GET", "/login"); assert conn.getresponse().status == 200
        body = "username=c1&password=pw"; conn.request("POST", "/login", body, {"Content-Type":"application/x-www-form-urlencoded"}); response = conn.getresponse(); cookie = response.getheader("Set-Cookie"); assert response.status == 303
        token = next(v.split(";", 1)[0] for v in cookie.split(" ") if v.startswith("bhondu_session=")); conn.request("GET", "/dashboard", headers={"Cookie": token}); assert conn.getresponse().status == 200
        csrf = PortalHandler.store.sessions[token.split("=",1)[1]]["csrf"]; data = f"csrf={csrf}&language=english&content=%3Cscript%3Ebad%3C%2Fscript%3E&original=on"
        conn.request("POST", "/submit", data, {"Content-Type":"application/x-www-form-urlencoded", "Cookie": token}); assert conn.getresponse().status == 303
        conn.request("GET", "/dashboard", headers={"Cookie": token}); page = conn.getresponse().read().decode(); assert "&lt;script&gt;bad&lt;/script&gt;" in page
        server.shutdown()

def test_protected_routes_reject_anonymous_and_bad_csrf():
    with TemporaryDirectory() as tmp:
        PortalHandler.store = PortalStore(Path(tmp)); server = ThreadingHTTPServer(("127.0.0.1", 0), PortalHandler); Thread(target=server.serve_forever, daemon=True).start(); conn = HTTPConnection("127.0.0.1", server.server_port)
        conn.request("GET", "/dashboard"); assert conn.getresponse().status == 403
        conn.request("POST", "/submit", "csrf=bad", {"Content-Type":"application/x-www-form-urlencoded"}); assert conn.getresponse().status == 403; server.shutdown()
