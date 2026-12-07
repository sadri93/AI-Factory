import asyncio
from importlib import import_module

import pytest


@pytest.mark.asyncio
async def test_fleet_engine_is_importable() -> None:
    package = await asyncio.to_thread(import_module, "fleet_engine")

    assert package.__name__ == "fleet_engine"
