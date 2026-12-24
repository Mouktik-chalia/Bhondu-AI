"""Local-only portal service built on first-party operations (stdlib only)."""
# ruff: noqa
from __future__ import annotations

import hashlib
import html
import json
import hmac
import secrets
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from .operations import append_audit, export_records, load_jsonl, progress, review_record


class PortalStore:
    """File-backed store; callers must provide an explicit actor for mutations."""
    def __init__(self, root: Path):
        self.root = root; self.audit = root / "audit.jsonl"; self.users = root / "users.jsonl"; self.incoming = root / "incoming.jsonl"
        self.sessions: dict[str, dict[str, str]] = {}

    def _users(self) -> list[dict[str, Any]]: return load_jsonl(self.users)
    def add_user(self, username: str, password: str, role: str) -> None:
        if role not in {"contributor", "reviewer", "admin"} or any(u["username"] == username for u in self._users()): raise ValueError("invalid or duplicate user")
        salt = secrets.token_hex(16); digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
        self.root.mkdir(parents=True, exist_ok=True); self.users.open("a", encoding="utf-8").write(f'{{"username":"{username}","role":"{role}","salt":"{salt}","password_hash":"{digest}"}}\n')
        append_audit(self.audit, "portal_user_registered", "system", details={"username": username, "role": role})

    def login(self, username: str, password: str) -> str:
        for user in self._users():
            if user["username"] == username:
                digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(user["salt"]), n=16384, r=8, p=1).hex()
                if hmac.compare_digest(digest, user["password_hash"]):
                    token = secrets.token_urlsafe(32); csrf = secrets.token_urlsafe(24); self.sessions[token] = {"username": username, "role": user["role"], "csrf": csrf}; return token
        raise PermissionError("invalid credentials")

    def authorize(self, token: str, role: str, csrf: str | None = None) -> dict[str, str]:
        session = self.sessions.get(token)
        if not session or (role not in {session["role"], "admin"}) or (csrf is not None and not hmac.compare_digest(csrf, session["csrf"])): raise PermissionError("unauthorized")
        return session

    def submit(self, token: str, record: dict[str, Any], csrf: str) -> None:
        session = self.authorize(token, "contributor", csrf)
        if record.get("author", {}).get("contributor_id") != session["username"]: raise PermissionError("author mismatch")
        record.setdefault("review", {})["status"] = "PENDING"
        with self.incoming.open("a", encoding="utf-8") as handle:
            handle.write(__import__("json").dumps(record, ensure_ascii=False) + "\n")
        append_audit(self.audit, "portal_record_submitted", session["username"], record.get("record_id"))

    def dashboard(self) -> dict[str, Any]:
        return progress(load_jsonl(self.incoming))


class PortalHandler(BaseHTTPRequestHandler):
    """Minimal local endpoint surface; bind only to 127.0.0.1."""
    store: PortalStore
    def _session(self) -> dict[str, str] | None:
        raw = self.headers.get("Cookie", "")
        token = next((x.split("=", 1)[1] for x in raw.split(";") if x.strip().startswith("bhondu_session=")), None)
        return self.store.sessions.get(token) if token else None

    def _page(self, title: str, body: str, status: int = 200) -> None:
        raw = f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title></head><body>{body}</body></html>".encode()
        self.send_response(status); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def _redirect(self, path: str, token: str | None = None) -> None:
        self.send_response(303); self.send_header("Location", path)
        if token: self.send_header("Set-Cookie", f"bhondu_session={token}; HttpOnly; SameSite=Strict; Path=/")
        self.end_headers()

    def do_GET(self) -> None:
        session = self._session()
        if self.path == "/health": self._json(200, {"status": "local-only"}); return
        if self.path == "/login": self._page("Login", "<h1>Login</h1><form method='post' action='/login'><input name='username'><input type='password' name='password'><button>Log in</button></form>"); return
        if self.path == "/register": self._page("Register", "<h1>Register</h1><form method='post' action='/register'><input name='username'><input type='password' name='password'><select name='role'><option value='contributor'>Contributor</option><option value='reviewer'>Reviewer</option></select><button>Register</button></form>"); return
        if self.path == "/dashboard" and session:
            own = [r for r in load_jsonl(self.store.incoming) if r.get("author", {}).get("contributor_id") == session["username"]]
            listing = "".join(f"<li>{html.escape(str(r.get('record_id')))}: {html.escape(str(r.get('content', '')))} ({html.escape(str(r.get('review', {}).get('status', 'PENDING')))})</li>" for r in own)
            self._page("Dashboard", f"<h1>Dashboard</h1><p>Signed in as {html.escape(session['username'])} ({html.escape(session['role'])})</p><pre>{html.escape(json.dumps(self.store.dashboard(), indent=2))}</pre><ul>{listing}</ul><a href='/submit'>New submission</a>"); return
        if self.path == "/submit" and session and session["role"] == "contributor":
            csrf = html.escape(session["csrf"]); self._page("Submit", f"<h1>New submission</h1><form method='post' action='/submit'><input type='hidden' name='csrf' value='{csrf}'><select name='language'><option>english</option><option>roman_hinglish</option><option>mixed</option></select><textarea name='content'></textarea><label><input type='checkbox' name='original'> I am the original author</label><label><input type='checkbox' name='third_party'> Third-party material included</label><button>Submit</button></form>"); return
        self._json(403 if self.path in {"/dashboard", "/submit"} else 404, {"error": "unauthorized" if self.path in {"/dashboard", "/submit"} else "not found"})

    def do_POST(self) -> None:
        from urllib.parse import parse_qs
        length = min(int(self.headers.get("Content-Length", "0")), 1_000_000); form = parse_qs(self.rfile.read(length).decode("utf-8", "replace")); session = self._session()
        if self.path == "/register":
            try: self.store.add_user(form.get("username", [""])[0], form.get("password", [""])[0], form.get("role", ["contributor"])[0]); self._redirect("/login")
            except (ValueError, TypeError): self._page("Registration failed", "Registration failed", 400)
            return
        if self.path == "/login":
            try: self._redirect("/dashboard", self.store.login(form.get("username", [""])[0], form.get("password", [""])[0]))
            except PermissionError: self._page("Login failed", "Invalid credentials", 401)
            return
        if self.path == "/submit" and session:
            try:
                self.store.authorize(next(k for k, v in self.store.sessions.items() if v is session), "contributor", form.get("csrf", [""])[0])
                record = {"record_id": secrets.token_hex(12), "content": form.get("content", [""])[0], "language": form.get("language", [""])[0], "author": {"contributor_id": session["username"]}, "authorship": {"original_author": "original" in form, "third_party_material": "third_party" in form}, "consent": {"reference": "portal-consent", "status": "active"}, "rights": {"verified": False, "commercial_training": False}, "review": {"status": "PENDING"}, "quality": {}, "duplicate": {}}
                self.store.submit(next(k for k, v in self.store.sessions.items() if v is session), record, form.get("csrf", [""])[0]); self._redirect("/dashboard")
            except (PermissionError, ValueError, StopIteration): self._page("Submission rejected", "Invalid authorization or CSRF token", 403)
            return
        self._json(403, {"error": "unauthorized"})
    def _json(self, status: int, payload: dict[str, Any]) -> None:
        raw = __import__("json").dumps(payload).encode(); self.send_response(status); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)


def serve(root: Path, host: str = "127.0.0.1", port: int = 8765) -> None:
    store = PortalStore(root); PortalHandler.store = store
    ThreadingHTTPServer((host, port), PortalHandler).serve_forever()
