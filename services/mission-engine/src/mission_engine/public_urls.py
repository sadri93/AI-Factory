from ipaddress import ip_address

from pydantic import HttpUrl

from mission_engine.redaction import has_url_credentials


def is_public_url(url: HttpUrl) -> bool:
    default_port = 443 if url.scheme == "https" else 80
    if url.port != default_port or has_url_credentials(str(url)) or not url.host:
        return False
    try:
        address = ip_address(url.host.strip("[]"))
    except ValueError:
        return True
    return address.is_global and not address.is_multicast
