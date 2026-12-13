"""Tests for the UNSET sentinel."""

from khulnasoft._internal.core.sentinel import UNSET, UnsetType


def test_unset_identity_and_type() -> None:
    assert UNSET is UNSET
    assert isinstance(UNSET, UnsetType)
    assert not isinstance(None, UnsetType)


def test_unset_repr() -> None:
    assert repr(UNSET) == "UNSET"
