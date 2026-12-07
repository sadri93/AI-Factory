from decimal import Decimal

from mission_engine.product_data import extract_products
from pydantic import HttpUrl

PAGE = HttpUrl("https://store.tn/smartphones")
SCHEMA_PRODUCT = b"""
<script type="application/ld+json">
{"@graph": [{"@type": "Product", "name": "Produit", "sku": "A1", "offers": {
    "@type": "Offer", "price": 549.900, "priceCurrency": "TND",
    "priceSpecification": {"priceType": "https://schema.org/StrikethroughPrice",
        "price": 699, "priceCurrency": "TND"}
}}]}
</script>
"""


def test_extracts_a_bounded_partial_page_from_complete_json_ld() -> None:
    body = (
        SCHEMA_PRODUCT
        + b'<script type="application/ld+json">{"@type":"Product","price":'
    )
    (product,) = extract_products(body, PAGE, truncated=True)
    assert product.price == Decimal("549.900")
    assert product.sku == "A1" and product.currency == "TND"
    assert product.promotion and product.promotion.original_price == Decimal("699")
    prices = {item.field: item for item in product.evidence}
    assert prices["price"].observed == "549.900"
    assert prices["price"].locator.endswith(".@graph[0].offers.price")
    assert prices["original_currency"].observed == "TND"


def test_catalogue_keeps_a_product_missing_price_and_uses_explicit_sale_prices() -> (
    None
):
    body = """
    <article class="product-miniature">
      <h2 class="product-title"><a href="/detail/phone">Téléphone &amp; câble</a></h2>
      <span class="regular-price">1 200,000 DT</span><span class="price">1 100,000 TND</span>
      <article class="product-miniature">
        <h2 class="product-title"><a href="/detail/other">Autre téléphone</a></h2>
        <span class="price">Nous contacter</span>
      </article>
    </article>
    """.encode()
    first, second = extract_products(body, PAGE, encoding="utf-8")
    assert first.name == "Téléphone & câble"
    assert first.url == HttpUrl("https://store.tn/detail/phone")
    assert first.price == Decimal("1100") and first.currency == "TND"
    assert first.promotion and first.promotion.original_price == Decimal("1200")
    assert second.price is None and second.currency is None and second.promotion is None


def test_a_partial_catalogue_cannot_turn_cut_text_into_a_price() -> None:
    cut_card = b"""
    <article class="product-miniature"><h2 class="product-title"><a href="/phone">Phone</a></h2>
    <span class="price">59
    """
    assert extract_products(cut_card, PAGE, truncated=True) == []


def test_explicit_main_product_price_takes_priority_over_metadata() -> None:
    body = (
        SCHEMA_PRODUCT
        + b"""
    <main class="type-product">
      <div class="summary"><p class="price"><del>700,000 DT</del><ins>600,000 DT</ins></p></div>
      <aside><p class="price">55 DT</p></aside>
    </main>
    """
    )
    (product,) = extract_products(body, PAGE)
    assert product.price == Decimal("600")
    assert product.promotion and product.promotion.original_price == Decimal("700")
    assert [ev.observed for ev in product.evidence if ev.field == "price"] == [
        "600,000 DT"
    ]
