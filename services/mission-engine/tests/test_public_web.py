import pytest
from mission_engine.public_web import PublicWeb, Response
from mission_engine_demos.ecommerce.scope import product_path, store_domain
from pydantic import HttpUrl

ROBOTS = "https://shop.tn/robots.txt"
PRODUCT = "https://shop.tn/products/phone"
ROBOTS_OPEN = Response(200, "text/plain", body=b"User-agent: *\nAllow: /\n")


class ScriptedWeb(PublicWeb):
    def __init__(self, responses: dict[str, Response]) -> None:
        self.scope_key = store_domain
        self.allows_page = product_path
        self.responses = responses
        self.requests: list[str] = []

    async def _get(self, url: str, max_bytes: int, accept: str) -> Response:
        self.requests.append(url)
        return self.responses[url]


@pytest.mark.asyncio
async def test_robots_refusal_keeps_the_discovered_query_and_skips_the_page() -> None:
    client = ScriptedWeb(
        {
            ROBOTS: Response(200, "text/plain", body=b"User-agent: *\nDisallow: /*?\n"),
        }
    )
    page = await client.fetch(HttpUrl(PRODUCT + "?tracking=example"))
    assert page.blocked
    assert page.error == "robots.txt disallows this URL."
    assert client.requests == [ROBOTS]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "response",
    [
        Response(503, "text/plain"),
        Response(200, "text/html", body=b"<h1>Access challenge</h1>"),
    ],
)
async def test_unavailable_robots_policy_prevents_collection(
    response: Response,
) -> None:
    client = ScriptedWeb({ROBOTS: response})
    page = await client.fetch(HttpUrl(PRODUCT))
    assert page.blocked
    assert client.requests == [ROBOTS]


@pytest.mark.asyncio
@pytest.mark.parametrize("redirect", ["https://other-store.tn/product", "/login"])
async def test_redirect_to_another_store_or_login_is_not_followed(
    redirect: str,
) -> None:
    client = ScriptedWeb(
        {ROBOTS: ROBOTS_OPEN, PRODUCT: Response(302, "text/html", redirect)}
    )
    page = await client.fetch(HttpUrl(PRODUCT))
    assert page.blocked
    assert client.requests == [ROBOTS, PRODUCT]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "suffix", ["?access_token=secret", "?X-Amz-Signature=secret", "?api_key=secret"]
)
async def test_authentication_urls_are_rejected_before_any_request(suffix: str) -> None:
    client = ScriptedWeb({})
    page = await client.fetch(HttpUrl(PRODUCT + suffix))
    assert page.blocked
    assert client.requests == []


@pytest.mark.asyncio
async def test_rechecks_robots_when_a_page_redirects_to_another_origin_of_the_store() -> (
    None
):
    other_robots = "https://www.shop.tn/robots.txt"
    client = ScriptedWeb(
        {
            ROBOTS: ROBOTS_OPEN,
            PRODUCT: Response(301, "text/html", "https://www.shop.tn/products/phone"),
            other_robots: Response(
                200, "text/plain", body=b"User-agent: AIFactory\nDisallow: /products\n"
            ),
        }
    )
    page = await client.fetch(HttpUrl(PRODUCT))
    assert page.blocked
    assert client.requests == [ROBOTS, PRODUCT, other_robots]


@pytest.mark.asyncio
async def test_access_denial_stops_without_a_retry() -> None:
    client = ScriptedWeb({ROBOTS: ROBOTS_OPEN, PRODUCT: Response(403, "text/html")})
    page = await client.fetch(HttpUrl(PRODUCT))
    assert page.blocked and page.status == 403
    assert client.requests == [ROBOTS, PRODUCT]
