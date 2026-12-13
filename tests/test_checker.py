import io
import unittest
from unittest.mock import MagicMock, patch
import urllib.error

import checker


class TestUrlHealthChecker(unittest.TestCase):
    @patch("checker.urllib.request.urlopen")
    def test_check_url_success(self, mock_urlopen):
        resp = MagicMock()
        resp.status = 200
        mock_urlopen.return_value.__enter__.return_value = resp

        res = checker.check_url("https://example.com")
        self.assertTrue(res.ok)
        self.assertEqual(res.status, 200)
        self.assertIsNone(res.error)

    @patch("checker.urllib.request.urlopen")
    def test_check_url_http_error(self, mock_urlopen):
        mock_urlopen.side_effect = urllib.error.HTTPError(
            "https://example.com/missing", 404, "Not Found", {}, io.BytesIO(b"")
        )
        res = checker.check_url("https://example.com/missing")
        self.assertFalse(res.ok)
        self.assertEqual(res.status, 404)

    @patch("checker.urllib.request.urlopen")
    def test_check_many_preserves_order(self, mock_urlopen):
        resp = MagicMock()
        resp.status = 200
        mock_urlopen.return_value.__enter__.return_value = resp

        urls = ["https://a.example", "https://b.example", "https://c.example"]
        results = checker.check_many(urls, workers=2)
        self.assertEqual([r.url for r in results], urls)
        self.assertTrue(all(r.ok for r in results))


if __name__ == "__main__":
    unittest.main()
