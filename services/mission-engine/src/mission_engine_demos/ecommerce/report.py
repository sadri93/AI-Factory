from html import escape
from pathlib import Path

from mission_engine.local_files import publish_text

from mission_engine_demos.ecommerce.models import (
    EcommerceMissionResult,
    EcommerceResult,
    Product,
    SiteStatus,
)

UNKNOWN = "Non renseigné"
SITE_LABELS = {
    SiteStatus.COLLECTED: "Collecté",
    SiteStatus.NO_PRODUCT: "Données produit non reconnues",
    SiteStatus.BLOCKED: "Accès refusé",
    SiteStatus.FAILED: "Échec",
    SiteStatus.TIMED_OUT: "Délai dépassé",
}


def _price(product: Product) -> str:
    if product.price is None:
        return UNKNOWN
    currency = product.currency or "devise non renseignée"
    return f"{product.price:f} {currency}"


def _promotion(product: Product) -> str:
    if product.promotion is None:
        return "Non observée"
    return f"{product.promotion.original_price:f} {product.promotion.currency} → {_price(product)}"


def _seconds(value: float | None) -> str:
    return UNKNOWN if value is None else f"{value:.2f} s"


def _cost(value: float | None) -> str:
    return UNKNOWN if value is None else f"{value:.6f} USD"


def _statistics(
    result: EcommerceMissionResult, collection: EcommerceResult | None
) -> list[tuple[str, str]]:
    usage = result.metrics.usage
    measurements = [
        ("Durée de la mission", _seconds(result.metrics.duration_seconds)),
        ("Appels de recherche Hermes", str(result.metrics.search_calls)),
        ("URL candidates", str(result.metrics.candidates)),
        ("Modèle", usage.model or UNKNOWN),
        (
            "Appels LLM",
            str(usage.llm_calls) if usage.llm_calls is not None else UNKNOWN,
        ),
        (
            "Tokens d’entrée",
            str(usage.input_tokens) if usage.input_tokens is not None else UNKNOWN,
        ),
        (
            "Tokens de sortie",
            str(usage.output_tokens) if usage.output_tokens is not None else UNKNOWN,
        ),
        (
            "Tokens de raisonnement",
            str(usage.reasoning_tokens)
            if usage.reasoning_tokens is not None
            else UNKNOWN,
        ),
        ("Coût LLM estimé", _cost(usage.estimated_cost_usd)),
    ]
    if collection is None:
        return measurements
    metrics = collection.metrics
    return [
        *measurements,
        ("Durée de la découverte", _seconds(metrics.discovery_seconds)),
        ("Durée de la collecte", _seconds(metrics.collection_seconds)),
        ("Domaines marchands candidats", str(metrics.domains_discovered)),
        ("Sites sélectionnés", str(metrics.sites_selected)),
        ("Sites tentés", str(metrics.sites_attempted)),
        ("Sites avec des produits", str(metrics.sites_collected)),
        ("Sites sans données produit", str(metrics.sites_without_products)),
        ("Sites bloqués", str(metrics.sites_blocked)),
        ("Sites en échec", str(metrics.sites_failed)),
        ("Sites hors délai", str(metrics.sites_timed_out)),
        ("Pages tronquées", str(metrics.sites_truncated)),
        ("Collectes simultanées au pic", str(metrics.peak_concurrency)),
        ("Produits", str(metrics.products)),
        ("Prix observés", str(metrics.prices_observed)),
        ("Promotions observées", str(metrics.promotions_observed)),
        ("Coût de la recherche web", _cost(metrics.web_search_cost_usd)),
    ]


def terminal_summary(result: EcommerceMissionResult) -> str:
    lines = [result.mission.name, f"Statut · {result.status.value}", ""]
    lines.extend(
        f"{label} · {value}" for label, value in _statistics(result, result.ecommerce)
    )
    for site in result.ecommerce.sites if result.ecommerce else []:
        marker = " · page tronquée" if site.truncated else ""
        lines += [
            "",
            f"{site.site} · {SITE_LABELS[site.status]} · {_seconds(site.latency_seconds)}{marker}",
        ]
        if site.error:
            lines.append(f"  {site.error}")
        for product in site.products[:3]:
            price = _price(product)
            promotion = (
                f" · promotion {_promotion(product)}" if product.promotion else ""
            )
            lines.append(f"  {product.name} · {price}{promotion}")
        if len(site.products) > 3:
            lines.append(
                f"  {len(site.products) - 3} autres produits dans les rapports."
            )
    if result.issues:
        lines.extend(
            [
                "",
                "Incidents de mission",
                *(f"  {issue.message}" for issue in result.issues),
            ]
        )
    return "\n".join(
        "".join(char for char in line if char.isprintable()) for line in lines
    )


def _product_row(product: Product) -> str:
    name = escape(product.name)
    if product.url:
        name = f'<a href="{escape(str(product.url))}" rel="noreferrer">{name}</a>'
    proof = "".join(
        f"<li><strong>{escape(item.field)}</strong> <code>{escape(item.locator)}</code>"
        f"<blockquote>{escape(item.observed)}</blockquote></li>"
        for item in product.evidence
    )
    return (
        f"<tr><th scope='row'>{name}</th><td>{escape(product.sku or UNKNOWN)}</td>"
        f"<td>{escape(_price(product))}</td><td>{escape(_promotion(product))}</td>"
        f"<td><details><summary>Preuves</summary><ul>{proof}</ul></details></td></tr>"
    )


def html_report(result: EcommerceMissionResult) -> str:
    name = escape(result.mission.name)
    metadata = "".join(
        f"<dt>{escape(label)}</dt><dd>{escape(value)}</dd>"
        for label, value in _statistics(result, result.ecommerce)
    )
    issues = "".join(f"<li>{escape(issue.message)}</li>" for issue in result.issues)
    sections = []
    for site in result.ecommerce.sites if result.ecommerce else []:
        requested = escape(str(site.requested_url))
        source = escape(str(site.resolved_url or site.requested_url))
        observed = escape(site.observed_at.isoformat()) if site.observed_at else UNKNOWN
        error = f"<p>{escape(site.error)}</p>" if site.error else ""
        truncated = (
            "<p>Réponse tronquée. Les données proviennent de la partie reçue.</p>"
            if site.truncated
            else ""
        )
        products = "".join(_product_row(product) for product in site.products)
        table = (
            "<div class='table'><table><thead><tr><th scope='col'>Produit</th>"
            "<th scope='col'>Référence</th><th scope='col'>Prix</th>"
            "<th scope='col'>Promotion</th><th scope='col'>Source des champs</th>"
            f"</tr></thead><tbody>{products}</tbody></table></div>"
            if products
            else ""
        )
        sections.append(
            f"<section><h2>{escape(site.site)}</h2>"
            f"<p>{SITE_LABELS[site.status]} · {_seconds(site.latency_seconds)}</p>"
            f'<p>Page source <a href="{source}" rel="noreferrer">{source}</a></p>'
            f"<p>URL demandée <code>{requested}</code> · Observation UTC {observed}</p>"
            f"{error}{truncated}{table}</section>"
        )
    incident_section = (
        f"<section><h2>Incidents de mission</h2><ul>{issues}</ul></section>"
        if issues
        else ""
    )
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}</title>
<style>
body {{ font-family: system-ui, sans-serif; line-height: 1.5; margin: auto; max-width: 76rem; padding: 1.5rem; color: #17283b; background: #f5f7fa; }}
section {{ background: white; margin: 1rem 0; padding: 1.25rem; border: 1px solid #d5dee8; border-radius: .5rem; }}
dt {{ font-weight: 650; }} dd {{ margin: 0 0 .45rem; }}
a {{ color: #005b83; overflow-wrap: anywhere; }} code {{ overflow-wrap: anywhere; }}
.table {{ overflow-x: auto; }} table {{ border-collapse: collapse; width: 100%; }}
th, td {{ text-align: left; vertical-align: top; padding: .65rem; border-bottom: 1px solid #d5dee8; }}
thead {{ background: #e9f2f7; }} blockquote {{ margin: .35rem 0 .65rem; }} summary {{ cursor: pointer; }}
</style></head>
<body><header><h1>{name}</h1><p>{escape(result.mission.objective)}</p>
<p>Statut · {escape(result.status.value)} · Exécution {result.run_id}</p></header>
<main><section><h2>Mesures de collecte</h2><dl>{metadata}</dl></section>
{incident_section}{"".join(sections)}</main></body></html>
"""


def save_html(result: EcommerceMissionResult, directory: Path) -> Path:
    return publish_text(directory / f"{result.run_id}.html", html_report(result))
