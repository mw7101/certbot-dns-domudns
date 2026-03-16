"""Certbot DNS-01 authenticator plugin for DomU DNS."""
import logging
from typing import Any, Callable, Optional

from certbot import errors
from certbot.plugins import dns_common

from .client import DomUDNSClient

logger = logging.getLogger(__name__)

CREDENTIALS_TEMPLATE = """\
# DomU DNS credentials
# Obtain a Named API Key in the DomU DNS dashboard under Settings → API-Schlüssel

dns_domudns_url = http://<your domudns url>
dns_domudns_api_key = <your named api key>
"""


class DomUDNSAuthenticator(dns_common.DNSAuthenticator):
    """DNS-01 authenticator that uses DomU DNS to fulfill challenges."""

    description = "Obtain certificates using a DNS TXT record via DomU DNS"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._client: Optional[DomUDNSClient] = None

    @classmethod
    def add_parser_arguments(
        cls, add: Callable[..., None], default_propagation_seconds: int = 30
    ) -> None:
        super().add_parser_arguments(add, default_propagation_seconds)
        add(
            "credentials",
            help="Path to DomU DNS credentials INI file",
        )

    def more_info(self) -> str:
        return (
            "This plugin configures a DNS TXT record using the DomU DNS API "
            "to fulfill a dns-01 ACME challenge."
        )

    def _setup_credentials(self) -> None:
        self.credentials = self._configure_credentials(
            "credentials",
            "DomU DNS credentials INI file",
            {
                "url": "DomU DNS base URL (e.g. http://<your domudns url>)",
                "api_key": "Named API key from the DomU DNS dashboard (e.g. <your named api key>)",
            },
        )

    def _get_domudns_client(self) -> DomUDNSClient:
        if self._client is None:
            self._client = DomUDNSClient(
                base_url=self.credentials.conf("url"),
                api_key=self.credentials.conf("api_key"),
            )
        return self._client

    def _perform(self, domain: str, validation_name: str, validation: str) -> None:
        """Add TXT record for the ACME challenge."""
        # certbot passes FQDN with trailing dot — strip it before sending to API
        clean_name = validation_name.rstrip(".")
        # Strip _acme-challenge. prefix so API receives the base domain
        if clean_name.startswith("_acme-challenge."):
            clean_domain = clean_name[len("_acme-challenge."):]
        else:
            clean_domain = clean_name
        try:
            self._get_domudns_client().add_txt_record(clean_domain, validation)
        except Exception as e:
            raise errors.PluginError(f"Failed to add TXT record: {e}") from e

    def _cleanup(self, domain: str, validation_name: str, validation: str) -> None:
        """Remove TXT record after the challenge."""
        clean_name = validation_name.rstrip(".")
        if clean_name.startswith("_acme-challenge."):
            clean_domain = clean_name[len("_acme-challenge."):]
        else:
            clean_domain = clean_name
        try:
            self._get_domudns_client().del_txt_record(clean_domain)
        except Exception as e:
            logger.warning("Failed to cleanup TXT record for %s: %s", clean_domain, e)
