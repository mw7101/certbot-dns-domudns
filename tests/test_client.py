"""Tests for DomUDNSClient."""
import unittest
from unittest.mock import MagicMock, patch

from certbot_dns_domudns._internal.client import DomUDNSClient


class TestDomUDNSClient(unittest.TestCase):
    def setUp(self):
        self.client = DomUDNSClient("http://dns1.example.local", "test-api-key")

    @patch("certbot_dns_domudns._internal.client.requests.Session.post")
    def test_add_txt_record(self, mock_post):
        mock_post.return_value = MagicMock(status_code=200)
        mock_post.return_value.raise_for_status = MagicMock()
        self.client.add_txt_record("example.com", "token123")
        mock_post.assert_called_once()
        _, kwargs = mock_post.call_args
        self.assertEqual(kwargs["json"]["domain"], "example.com")
        self.assertEqual(kwargs["json"]["txt_value"], "token123")

    @patch("certbot_dns_domudns._internal.client.requests.Session.post")
    def test_del_txt_record(self, mock_post):
        mock_post.return_value = MagicMock(status_code=200)
        mock_post.return_value.raise_for_status = MagicMock()
        self.client.del_txt_record("example.com")
        mock_post.assert_called_once()
        _, kwargs = mock_post.call_args
        self.assertEqual(kwargs["json"]["domain"], "example.com")


if __name__ == "__main__":
    unittest.main()
