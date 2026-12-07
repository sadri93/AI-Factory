from urllib.parse import unquote

from pydantic import HttpUrl

RESTRICTED_PATHS = {
    "account",
    "cart",
    "checkout",
    "connexion",
    "login",
    "mon-compte",
    "panier",
}


def store_domain(url: HttpUrl) -> str | None:
    labels = (url.host or "").lower().rstrip(".").split(".")
    if len(labels) < 2 or labels[-1] != "tn":
        return None
    suffix = ".".join(labels[-2:])
    if suffix in {"com.tn", "net.tn", "org.tn"}:
        return ".".join(labels[-3:]) if len(labels) >= 3 else None
    return suffix


def product_path(url: HttpUrl) -> bool:
    segments = set(unquote(url.path or "").lower().split("/")) - {""}
    return bool(segments) and not (segments & RESTRICTED_PATHS)
