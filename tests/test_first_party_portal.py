from pathlib import Path
from tempfile import TemporaryDirectory
# ruff: noqa
import pytest
from bhondu_ai.data.portal import PortalStore

def test_authentication_roles_and_csrf():
    with TemporaryDirectory() as tmp:
        store = PortalStore(Path(tmp)); store.add_user("reviewer", "secret", "reviewer")
        token = store.login("reviewer", "secret"); session = store.sessions[token]
        assert store.authorize(token, "reviewer")["role"] == "reviewer"
        with pytest.raises(PermissionError): store.authorize(token, "contributor")
        with pytest.raises(PermissionError): store.authorize(token, "reviewer", "wrong")

def test_invalid_login_and_duplicate_user_rejected():
    with TemporaryDirectory() as tmp:
        store = PortalStore(Path(tmp)); store.add_user("admin", "secret", "admin")
        with pytest.raises(PermissionError): store.login("admin", "bad")
        with pytest.raises(ValueError): store.add_user("admin", "secret", "admin")
