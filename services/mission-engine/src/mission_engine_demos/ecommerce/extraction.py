import json
import re
from collections.abc import Iterator
from decimal import Decimal
from urllib.parse import urljoin

from lxml.etree import ParserError
from lxml.html import HtmlElement, HTMLParser, fromstring
from mission_engine.artifacts import Artifact, ArtifactStore, CaptureStatus
from mission_engine.public_urls import is_public_url
from pydantic import HttpUrl, ValidationError

from mission_engine_demos.ecommerce.models import (
    Evidence,
    EvidenceField,
    Product,
    Promotion,
)
from mission_engine_demos.ecommerce.scope import product_path, store_domain

PRODUCT_LIMIT = 12
CLOSED_SCRIPT = re.compile(rb"</script\s*>", re.IGNORECASE)
MONEY = re.compile(
    r"(?P<amount>(?:[0-9]{1,3}(?:[ \u00a0\u202f][0-9]{3})+|[0-9]+)(?:[.,][0-9]{1,6})?)"
    r"(?:\s*(?P<currency>[A-Z]{3}|DT|د\.ت\.?))?",
    re.IGNORECASE,
)


def _literal(value: object) -> str:
    if isinstance(value, str) and len(value) <= 500:
        return value.strip()
    if isinstance(value, (int, Decimal)) and not isinstance(value, bool):
        return str(value)[:501]
    return ""


def _currency(value: str) -> str | None:
    code = value.upper()
    if code in {"DT", "د.ت", "د.ت."}:
        return "TND"
    return code if code in {"TND", "EUR", "USD"} else None


def _money(value: str) -> tuple[Decimal | None, str | None]:
    match = MONEY.fullmatch(value)
    if not match:
        return None, None
    digits = "".join(match["amount"].split()).replace(",", ".")
    amount = Decimal(digits)
    return (amount, _currency(match["currency"] or "")) if amount > 0 else (None, None)


def _same_store_url(base: HttpUrl, value: str) -> HttpUrl | None:
    if not value:
        return None
    try:
        target = HttpUrl(urljoin(str(base), value))
    except (ValueError, ValidationError):
        return None
    if (
        is_public_url(target)
        and store_domain(target) == store_domain(base)
        and product_path(target)
    ):
        return target
    return None


def _located_objects(
    value: object, path: str
) -> Iterator[tuple[dict[str, object], str]]:
    if isinstance(value, dict):
        yield value, path
    elif isinstance(value, list):
        for index, item in enumerate(value):
            if isinstance(item, dict):
                yield item, f"{path}[{index}]"


def _schema_types(value: object) -> set[str]:
    values = value if isinstance(value, list) else [value]
    return {
        entry.rstrip("/").rsplit("/", 1)[-1]
        for entry in values
        if isinstance(entry, str)
    }


def _product_from_schema(
    data: dict[str, object], page: HttpUrl, locator: str
) -> Product | None:
    name = _literal(data.get("name"))
    if not name:
        return None
    raw_url = _literal(data.get("url"))
    url = _same_store_url(page, raw_url) if raw_url else page
    if url is None:
        return None
    product = Product(
        name=name,
        url=url,
        sku=_literal(data.get("sku")) or None,
        evidence=[Evidence(field="name", locator=f"{locator}.name", observed=name)],
    )
    if product.sku:
        product.evidence.append(
            Evidence(field="sku", locator=f"{locator}.sku", observed=product.sku)
        )
    raw_offers = data.get("offers")
    offers = list(_located_objects(raw_offers, f"{locator}.offers"))
    if len(offers) != 1:
        return product
    offer, offer_locator = offers[0]
    offer_url = _literal(offer.get("url"))
    if _schema_types(offer.get("@type")) - {"Offer"} or (
        offer_url and _same_store_url(page, offer_url) is None
    ):
        return product
    price = _literal(offer.get("price"))
    currency = _literal(offer.get("priceCurrency"))
    price_locator = offer_locator
    raw_specs = offer.get("priceSpecification")
    specs = list(_located_objects(raw_specs, f"{offer_locator}.priceSpecification"))
    if not price and len(specs) == 1:
        spec, spec_path = specs[0]
        if not (spec.get("priceType") or spec.get("validForMemberTier")):
            price = _literal(spec.get("price"))
            currency = _literal(spec.get("priceCurrency"))
            price_locator = spec_path
    amount, inline_currency = _money(price)
    if amount is None:
        return product
    explicit_currency = _currency(currency)
    if inline_currency and explicit_currency and inline_currency != explicit_currency:
        return product
    product.price, product.currency = amount, explicit_currency or inline_currency
    product.evidence.append(
        Evidence(field="price", observed=price, locator=f"{price_locator}.price")
    )
    if explicit_currency:
        product.evidence.append(
            Evidence(
                field="currency",
                observed=currency,
                locator=f"{price_locator}.priceCurrency",
            )
        )
    for spec, spec_path in specs:
        if "StrikethroughPrice" not in _schema_types(spec.get("priceType")) or spec.get(
            "validForMemberTier"
        ):
            continue
        old_raw = _literal(spec.get("price"))
        old, old_inline = _money(old_raw)
        old_raw_currency = _literal(spec.get("priceCurrency"))
        old_currency = _currency(old_raw_currency) or old_inline
        if (
            old is not None
            and old > amount
            and old_currency
            and old_currency == product.currency
            and (old_inline is None or old_inline == old_currency)
        ):
            product.promotion = Promotion(original_price=old, currency=old_currency)
            product.evidence.append(
                Evidence(
                    field="original_price",
                    observed=old_raw,
                    locator=f"{spec_path}.price",
                )
            )
            if old_raw_currency:
                product.evidence.append(
                    Evidence(
                        field="original_currency",
                        observed=old_raw_currency,
                        locator=f"{spec_path}.priceCurrency",
                    )
                )
            break
    return product


def _schema_products(document: HtmlElement, page: HttpUrl) -> Iterator[Product]:
    for script in document.xpath('//script[@type="application/ld+json"]'):
        locator = script.getroottree().getpath(script)
        try:
            payload = json.loads(script.text or "", parse_float=Decimal)
        except (ValueError, RecursionError):
            continue
        for root, path in _located_objects(payload, f"{locator} JSON"):
            nodes = [(root, path)]
            nodes.extend(_located_objects(root.get("@graph"), f"{path}.@graph"))
            for node, source in nodes:
                if "Product" in _schema_types(node.get("@type")):
                    product = _product_from_schema(node, page, source)
                    if product is not None:
                        yield product


def _evidence(node: HtmlElement, field: EvidenceField) -> Evidence:
    return Evidence(
        field=field,
        locator=node.getroottree().getpath(node),
        observed=node.text_content().strip(),
    )


def _matching_prices(
    nodes: list[HtmlElement], field: EvidenceField
) -> tuple[Decimal | None, str | None, Evidence | None]:
    observed = [
        (_money(value), node)
        for node in nodes
        if (value := node.text_content().strip())
    ]
    if not observed:
        return None, None, None
    price, currency = observed[0][0]
    if price is None or any(pair != (price, currency) for pair, _ in observed):
        return None, None, None
    return price, currency, _evidence(observed[0][1], field)


def _set_displayed_prices(
    product: Product,
    current: list[HtmlElement],
    previous: list[HtmlElement],
) -> None:
    price, currency, proof = _matching_prices(current, "price")
    if price is None or proof is None:
        return
    product.price, product.currency = price, currency
    product.evidence = [
        item for item in product.evidence if item.field in {"name", "sku"}
    ]
    product.evidence.append(proof)
    product.promotion = None
    old, old_currency, previous_proof = _matching_prices(previous, "original_price")
    if (
        old is not None
        and old > price
        and currency
        and old_currency == currency
        and previous_proof
    ):
        product.promotion = Promotion(original_price=old, currency=currency)
        product.evidence.append(previous_proof)


def _card_nodes(card: HtmlElement, class_name: str) -> list[HtmlElement]:
    return [
        node
        for node in card.find_class(class_name)
        if next(
            (
                parent
                for parent in node.iterancestors()
                if set(parent.get("class", "").split())
                & {"product-miniature", "product-item"}
            ),
            None,
        )
        is card
    ]


def _card_product(card: HtmlElement, page: HttpUrl) -> Product | None:
    titles = (
        _card_nodes(card, "product-title")
        or _card_nodes(card, "product_name")
        or _card_nodes(card, "product-item-link")
        or _card_nodes(card, "product-name")
    )
    if not titles:
        return None
    title = titles[0]
    name = _literal(title.text_content())
    links = [title] if title.tag == "a" else title.xpath(".//a[@href]")
    if not name or not links:
        return None
    url = _same_store_url(page, links[0].get("href", ""))
    if url is None:
        return None
    price_nodes = _card_nodes(card, "price")
    old_containers = _card_nodes(card, "old-price")
    struck = _card_nodes(card, "regular-price") + old_containers
    for old in old_containers:
        struck.extend(old.find_class("price"))
    old_nodes = [
        node for node in struck if not node.find_class("price") or node in price_nodes
    ]
    product = Product(name=name, url=url, evidence=[_evidence(title, "name")])
    _set_displayed_prices(
        product, [node for node in price_nodes if node not in struck], old_nodes
    )
    return product


def _prefer_main_price(document: HtmlElement, product: Product) -> None:
    main = [node for node in document.find_class("type-product") if node.tag == "main"]
    if len(main) != 1:
        return
    scopes = main[0].find_class("product-card__price-new")
    if not scopes:
        details = main[0].find_class("summary")
        scopes = details[0].find_class("price") if len(details) == 1 else []
    if len(scopes) == 1:
        current = scopes[0].xpath(".//ins")
        previous = scopes[0].xpath(".//del")
        _set_displayed_prices(product, current or [scopes[0]], previous)


def _extract_html(
    body: bytes, page: HttpUrl, *, truncated: bool = False, encoding: str | None = None
) -> list[Product]:
    if truncated:
        # A recovered HTML node could contain a cut price. Only closed script blocks
        # containing fully parseable JSON are reliable in a partial response.
        end = 0
        for closing_tag in CLOSED_SCRIPT.finditer(body):
            end = closing_tag.end()
        body = body[:end]
    try:
        document = fromstring(
            body, parser=HTMLParser(encoding=encoding, no_network=True)
        )
    except (LookupError, ParserError, ValueError):
        return []
    products: dict[tuple[HttpUrl | None, str, str | None], Product] = {}
    structured = list(_schema_products(document, page))
    if structured:
        if len(structured) == 1 and not truncated:
            _prefer_main_price(document, structured[0])
        candidates = structured
    elif not truncated:
        cards = document.find_class("product-miniature") + document.find_class(
            "product-item"
        )
        candidates = (
            product for card in cards if (product := _card_product(card, page))
        )
    else:
        return []
    for product in candidates:
        products.setdefault((product.url, product.name, product.sku), product)
        if len(products) >= PRODUCT_LIMIT:
            break
    return list(products.values())


def extract_products(artifact: Artifact, store: ArtifactStore) -> list[Product]:
    if artifact.status != CaptureStatus.CAPTURED or not artifact.resolved_ref:
        return []
    if artifact.media_type not in {"text/html", "application/xhtml+xml"}:
        return []
    products = _extract_html(
        store.read(artifact.id),
        HttpUrl(artifact.resolved_ref),
        truncated=artifact.truncated,
        encoding=artifact.encoding,
    )
    for product in products:
        for evidence in product.evidence:
            evidence.artifact_id = artifact.id
    return products
