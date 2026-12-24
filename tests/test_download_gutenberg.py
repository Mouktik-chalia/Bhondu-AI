"""Unit tests for scripts/download_gutenberg.py (offline mocked fetchers)."""

from __future__ import annotations

import json
import ssl
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from download_gutenberg import (  # noqa: E402
    _default_fetcher,
    build_ssl_context,
    compute_sha256_bytes,
    download_book,
    load_allowlist_from_manifest,
    save_acquisition_manifest,
)


class TestDownloadGutenberg(unittest.TestCase):
    def test_download_saves_file_sha256_and_manifest_flags(self) -> None:
        sample = b"Project Gutenberg sample text for testing."

        def ok_fetcher(url: str, timeout: float, max_bytes: int) -> bytes:
            return sample

        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            rec, downloaded = download_book(11, out, fetcher=ok_fetcher)
            self.assertTrue(downloaded)
            self.assertEqual(rec.gutenberg_id, 11)
            self.assertEqual(rec.size_bytes, len(sample))
            self.assertEqual(rec.sha256, compute_sha256_bytes(sample))
            self.assertEqual(rec.acquisition_status, "downloaded")
            self.assertEqual(rec.copyright_review_status, "human_legal_review_required")
            self.assertFalse(rec.approved_for_training)

            manifest_path = save_acquisition_manifest([rec], out / "acquisition_manifest.json")
            payload = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["books"]), 1)
            self.assertFalse(payload["books"][0]["approved_for_training"])

            # Duplicate download skips fetching and keeps exact file.
            def fail_if_called(url: str, timeout: float, max_bytes: int) -> bytes:
                raise AssertionError("Should not re-download existing file")

            rec2, downloaded2 = download_book(11, out, fetcher=fail_if_called)
            self.assertFalse(downloaded2)
            self.assertEqual(rec2.sha256, rec.sha256)

    def test_invalid_gutenberg_id_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(ValueError):
                download_book(999999, Path(tmpdir))

    def test_http_failure_raises_runtime_error(self) -> None:
        def failing_fetcher(url: str, timeout: float, max_bytes: int) -> bytes:
            raise urllib.error.URLError("network unreachable")

        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(RuntimeError):
                download_book(84, Path(tmpdir), retries=1, fetcher=failing_fetcher)

    def test_oversized_and_non_utf8_rejected(self) -> None:
        def big_fetcher(url: str, timeout: float, max_bytes: int) -> bytes:
            return b"a" * (max_bytes + 1)

        def bad_utf8_fetcher(url: str, timeout: float, max_bytes: int) -> bytes:
            return b"\xff\xfe\xfa"

        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(ValueError):
                download_book(1342, Path(tmpdir), max_bytes=100, fetcher=big_fetcher)
            with self.assertRaises(UnicodeDecodeError):
                download_book(1342, Path(tmpdir), fetcher=bad_utf8_fetcher)

    def test_ssl_context_uses_certifi_and_enforces_verification(self) -> None:
        fake_certifi = mock.MagicMock()
        fake_certifi.where.return_value = "C:/fake/cacert.pem"
        fake_ctx = mock.MagicMock(spec=ssl.SSLContext)

        with (
            mock.patch.dict(sys.modules, {"certifi": fake_certifi}),
            mock.patch("download_gutenberg.ssl.create_default_context", return_value=fake_ctx) as m,
        ):
            ctx = build_ssl_context()
            m.assert_called_once_with(cafile="C:/fake/cacert.pem")
            self.assertIs(ctx, fake_ctx)
            self.assertTrue(ctx.check_hostname)
            self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)

    def test_missing_certifi_raises_clear_error(self) -> None:
        with mock.patch.dict(sys.modules, {"certifi": None}):
            with self.assertRaises(ImportError) as ctx:
                build_ssl_context()
            self.assertIn("pip install certifi", str(ctx.exception))

    def test_default_fetcher_passes_ssl_context_and_checks_redirect_https(self) -> None:
        fake_ctx = mock.MagicMock(spec=ssl.SSLContext)
        fake_resp = mock.MagicMock()
        fake_resp.geturl.return_value = "http://www.gutenberg.org/insecure.txt"
        fake_resp.__enter__.return_value = fake_resp
        fake_resp.__exit__.return_value = False

        with (
            mock.patch("download_gutenberg.build_ssl_context", return_value=fake_ctx),
            mock.patch("download_gutenberg.urllib.request.urlopen", return_value=fake_resp) as m,
        ):
            with self.assertRaises(ValueError):
                _default_fetcher("https://www.gutenberg.org/ebooks/11.txt.utf-8", 10.0, 1024)
            _, kwargs = m.call_args
            self.assertIs(kwargs["context"], fake_ctx)

    def test_configurable_allowlist_and_protected_ids(self) -> None:
        allowlist = load_allowlist_from_manifest(Path("data/gutenberg_expansion_candidates.json"))
        self.assertEqual(len(allowlist), 20)
        self.assertIn(1260, allowlist)
        self.assertNotIn(11, allowlist)

        def ok_fetcher(url: str, timeout: float, max_bytes: int) -> bytes:
            return b"Sample public domain text."

        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            rec, downloaded = download_book(1260, out, fetcher=ok_fetcher, allowlist=allowlist)
            self.assertTrue(downloaded)
            self.assertEqual(rec.gutenberg_id, 1260)
            self.assertFalse(rec.approved_for_training)

            # Protected baseline ID 11 cannot be overwritten even with skip_existing=False.
            orig = out / "pg11_alice_in_wonderland.txt"
            orig.write_bytes(b"Original protected Alice content.")

            def must_not_run(url: str, timeout: float, max_bytes: int) -> bytes:
                raise AssertionError("Protected book must never be overwritten")

            rec11, dl11 = download_book(11, out, fetcher=must_not_run, skip_existing=False)
            self.assertFalse(dl11)
            self.assertEqual(rec11.size_bytes, len(b"Original protected Alice content."))
            self.assertEqual(orig.read_bytes(), b"Original protected Alice content.")


if __name__ == "__main__":
    unittest.main()
