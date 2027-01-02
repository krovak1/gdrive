import base64
import hashlib
import io
import json
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import odcore as core


class LoginTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cfg = core.Config(folder.name)
        self.auth = core.Auth(self.cfg)
        self.file = Path(folder.name) / "credentials.json"
        self.registration = dict(client_id=core.DEFAULT_CLIENT_ID, client_secret="sample-only",
                                 redirect_uris=["http://localhost"])
        self.file.write_text(json.dumps({"installed": self.registration}))

    def browser(self, url):
        self.params = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        base = self.params["redirect_uri"][0]
        open_local = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
        with self.assertRaises(urllib.error.HTTPError) as err:
            open_local(base + "?state=wrong&code=wrong", timeout=3)
        self.assertEqual(err.exception.code, 400)
        with open_local(base + "?code=abc&state=" + self.params["state"][0], timeout=3) as r:
            self.assertNotIn("Přihlášení dokončeno", r.read().decode())

    def test_code_and_refresh(self):
        self.auth.import_registration(self.file)
        with patch("odcore._form_post", side_effect=[
            dict(access_token="first", refresh_token="refresh", expires_in=0),
            dict(access_token="second")]) as post:
            self.auth.login(self.browser, timeout=4)
            self.assertEqual(core.Auth(self.cfg).access_token(), "second")
            for call in post.call_args_list:
                self.assertEqual(call.args[1]["client_secret"], "sample-only")
            data = post.call_args_list[0].args[1]
            digest = hashlib.sha256(data["code_verifier"].encode()).digest()
            self.assertEqual(base64.urlsafe_b64encode(digest).decode().rstrip("="),
                             self.params["code_challenge"][0])
            self.assertEqual(data["redirect_uri"], self.params["redirect_uri"][0])
            self.assertNotIn("sample-only", self.auth.file.read_text())

    def test_invalid_registration_preserves_existing(self):
        self.auth.import_registration(self.file)
        for obj in [{"web": self.registration}, {"installed": {"client_id": core.DEFAULT_CLIENT_ID}}]:
            self.file.write_text(json.dumps(obj))
            with self.assertRaises(core.AuthError):
                self.auth.import_registration(self.file)
            self.assertEqual(self.auth.credentials()["client_secret"], "sample-only")

    def test_missing_secret(self):
        error = urllib.error.HTTPError("https://oauth2.googleapis.com/token", 400, "", {},
            io.BytesIO(b'{"error":"invalid_request","error_description":"client_secret is missing."}'))
        with patch("urllib.request.urlopen", side_effect=error):
            with self.assertRaisesRegex(core.RegistrationRequired, "Pokročilé"):
                self.auth.login(self.browser, timeout=4)
        self.assertFalse(self.auth.logged_in())
        self.assertFalse(self.auth.file.exists())

    def test_provisioned_desktop_login(self):
        self.file.rename(self.cfg.dir / "gdrive-desktop.json")
        with patch("odcore._form_post", return_value=dict(access_token="ok", refresh_token="rt")) as post:
            self.auth.login(self.browser, timeout=4)
            self.assertTrue(self.auth.logged_in())
            self.assertNotIn("client_secret", self.params)
            self.assertEqual(self.params["client_id"], [core.DEFAULT_CLIENT_ID])
            self.assertEqual(post.call_args.args[1]["client_secret"], "sample-only")

    def test_import_takes_precedence_over_default(self):
        self.file.rename(self.cfg.dir / "gdrive-desktop.json")
        custom = dict(self.registration, client_id="custom.apps.googleusercontent.com")
        self.file.write_text(json.dumps({"installed": custom}))
        self.auth.import_registration(self.file)
        self.assertEqual(self.auth.credentials()["client_id"], custom["client_id"])

    def test_refresh_never_uses_another_registration(self):
        self.auth._store(dict(access_token="expired", expires_in=0, refresh_token="rt"),
                         cid="other.apps.googleusercontent.com")
        with patch("odcore._form_post") as post:
            with self.assertRaises(core.AuthError):
                self.auth.access_token()
            post.assert_not_called()
