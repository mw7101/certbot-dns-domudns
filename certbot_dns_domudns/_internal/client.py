"""DomU DNS API client for ACME DNS-01 challenges."""
import requests


class DomUDNSClient:
    """HTTP client for the DomU DNS ACME DNS-01 API."""

    def __init__(self, base_url: str, api_key: str, timeout: int = 30) -> None:
        self._base_url = base_url.rstrip("/")
        self._session = requests.Session()
        self._session.headers["Authorization"] = f"Bearer {api_key}"
        self._session.headers["Content-Type"] = "application/json"
        self._timeout = timeout

    def add_txt_record(self, domain: str, txt_value: str) -> None:
        """Store an ACME DNS-01 challenge TXT record.

        Args:
            domain: Domain name without _acme-challenge. prefix and without trailing dot.
            txt_value: The ACME challenge token.

        Raises:
            requests.HTTPError: When the API returns a non-2xx status code.
        """
        response = self._session.post(
            f"{self._base_url}/api/acme/dns-01/present",
            json={"domain": domain, "txt_value": txt_value},
            timeout=self._timeout,
        )
        response.raise_for_status()

    def del_txt_record(self, domain: str) -> None:
        """Remove an ACME DNS-01 challenge TXT record.

        Args:
            domain: Domain name without _acme-challenge. prefix and without trailing dot.

        Raises:
            requests.HTTPError: When the API returns a non-2xx status code.
        """
        response = self._session.post(
            f"{self._base_url}/api/acme/dns-01/cleanup",
            json={"domain": domain},
            timeout=self._timeout,
        )
        response.raise_for_status()
