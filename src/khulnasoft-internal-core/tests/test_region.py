"""Tests for shared region resolution."""

import pytest

from khulnasoft._internal.core.region import (
    CURRENT_REGION,
    CurrentRegion,
    RegionInput,
    resolve_region,
)


@pytest.mark.parametrize(
    ("region", "fallback", "environment", "expected"),
    [
        (None, None, None, None),
        (None, "iad1", None, "iad1"),
        ("sfo1", "iad1", None, "sfo1"),
        (CURRENT_REGION, None, "iad1", "iad1"),
        (CURRENT_REGION, None, None, None),
        (CURRENT_REGION, "cdg1", "iad1", "iad1"),
        (None, CURRENT_REGION, "iad1", "iad1"),
        (None, CURRENT_REGION, None, None),
    ],
)
def test_resolve_region(
    monkeypatch: pytest.MonkeyPatch,
    region: RegionInput,
    fallback: RegionInput,
    environment: str | None,
    expected: str | None,
) -> None:
    if environment is None:
        monkeypatch.delenv("KHULNASOFT_REGION", raising=False)
    else:
        monkeypatch.setenv("KHULNASOFT_REGION", environment)

    resolved = resolve_region(region, fallback=fallback)

    assert resolved == expected


def test_current_region_is_a_singleton() -> None:
    assert CURRENT_REGION is CURRENT_REGION
    assert isinstance(CURRENT_REGION, CurrentRegion)
    assert not isinstance("iad1", CurrentRegion)
