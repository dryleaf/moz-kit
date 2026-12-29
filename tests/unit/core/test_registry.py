# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.core.registry."""

from collections.abc import Callable, Sequence
from typing import Protocol, runtime_checkable

import pytest

from mozkit.core.constants import DEFAULT_PROVIDER_GROUP
from mozkit.core.errors import ConfigurationError, ProviderNotFoundError
from mozkit.core.registry import EntryPointLike, PluginRegistry


@runtime_checkable
class _EchoProvider(Protocol):
    def echo(self, value: str) -> str:
        """Echo the input value."""
        ...


class _SimpleEcho:
    def __init__(self, prefix: str) -> None:
        self._prefix = prefix

    def echo(self, value: str) -> str:
        """Return value prefixed with this provider's tag."""
        return f"{self._prefix}:{value}"


class _FakeEntryPoint:
    def __init__(self, name: str, loader: Callable[[], object]) -> None:
        self._name = name
        self._loader = loader
        self.load_count = 0

    @property
    def name(self) -> str:
        """Entry-point name."""
        return self._name

    def load(self) -> object:
        """Invoke loader and increment call count."""
        self.load_count += 1
        return self._loader()


def _make_loader(entries: Sequence[EntryPointLike]) -> Callable[[str], Sequence[EntryPointLike]]:
    def _load(_group: str) -> Sequence[EntryPointLike]:
        return entries

    return _load


def test_default_group_and_empty_discovery() -> None:
    """Default registry targets mozkit.providers and safely handles empty groups."""
    registry: PluginRegistry[object] = PluginRegistry()
    assert registry.entry_point_group == DEFAULT_PROVIDER_GROUP
    assert isinstance(registry.list_names(), tuple)
    assert registry.has("nonexistent_provider_xyz") is False


@pytest.mark.parametrize("bad_group", ["", "   ", " mozkit.providers "])
def test_invalid_entry_point_group_rejected(bad_group: str) -> None:
    """Blank or padded entry-point group names raise ConfigurationError."""
    with pytest.raises(ConfigurationError, match="Entry-point group"):
        PluginRegistry(entry_point_group=bad_group)


@pytest.mark.parametrize("bad_name", ["", "   ", " mpesa "])
def test_invalid_provider_name_rejected(bad_name: str) -> None:
    """Blank or padded provider names raise ConfigurationError."""
    registry: PluginRegistry[_EchoProvider] = PluginRegistry(
        expected_type=_EchoProvider,
        entry_points_loader=_make_loader(()),
    )
    provider = _SimpleEcho("ok")

    with pytest.raises(ConfigurationError, match="Provider name"):
        registry.register(bad_name, provider)
    with pytest.raises(ConfigurationError, match="Provider name"):
        registry.register_factory(bad_name, lambda: provider)
    with pytest.raises(ConfigurationError, match="Provider name"):
        registry.get(bad_name)


def test_manual_register_duplicate_guard_and_overwrite() -> None:
    """Manual registration rejects duplicates unless overwrite=True."""
    registry: PluginRegistry[_EchoProvider] = PluginRegistry(
        expected_type=_EchoProvider,
        entry_points_loader=_make_loader(()),
    )
    first = _SimpleEcho("first")
    second = _SimpleEcho("second")

    registry.register("mpesa", first)
    assert registry.has("mpesa") is True
    assert registry.list_names() == ("mpesa",)
    assert registry.get("mpesa") is first

    with pytest.raises(ConfigurationError, match="already registered"):
        registry.register("mpesa", second)

    registry.register("mpesa", second, overwrite=True)
    assert registry.get("mpesa").echo("hi") == "second:hi"


def test_register_factory_is_lazy_and_cached() -> None:
    """Manual factory is called once on first get() and cached thereafter."""
    calls = 0

    def _build() -> _EchoProvider:
        nonlocal calls
        calls += 1
        return _SimpleEcho(f"run{calls}")

    registry: PluginRegistry[_EchoProvider] = PluginRegistry(
        expected_type=_EchoProvider,
        entry_points_loader=_make_loader(()),
    )
    registry.register_factory("emola", _build)

    assert registry.has("emola") is True
    assert registry.list_names() == ("emola",)
    assert calls == 0

    first = registry.get("emola")
    second = registry.get("emola")
    assert first is second
    assert calls == 1


def test_entry_point_lazy_loading_caching_and_factory_support() -> None:
    """Entry points are not imported by has/list_names and load once on get()."""
    direct = _SimpleEcho("direct")
    ep_direct = _FakeEntryPoint("alpha", lambda: direct)
    ep_factory = _FakeEntryPoint("beta", lambda: lambda: _SimpleEcho("factory"))

    registry: PluginRegistry[_EchoProvider] = PluginRegistry(
        expected_type=_EchoProvider,
        entry_points_loader=_make_loader((ep_factory, ep_direct)),
    )

    assert registry.list_names() == ("alpha", "beta")
    assert registry.has("alpha") is True
    assert registry.has("missing") is False
    assert ep_direct.load_count == 0
    assert ep_factory.load_count == 0

    assert registry.get("alpha") is direct
    assert registry.get("alpha") is direct
    assert ep_direct.load_count == 1
    assert registry.has("alpha") is True

    assert registry.get("beta").echo("ok") == "factory:ok"
    assert registry.get("beta").echo("ok") == "factory:ok"
    assert ep_factory.load_count == 1


def test_entry_point_callable_preserved_when_expected_type_is_none() -> None:
    """Callables are returned uninvoked when expected_type is None."""

    def _plugin() -> str:
        return "value"

    ep = _FakeEntryPoint("fn", lambda: _plugin)
    registry: PluginRegistry[Callable[[], str]] = PluginRegistry(
        entry_points_loader=_make_loader((ep,)),
    )
    assert registry.get("fn") is _plugin


def test_manual_override_precedence_and_unregister_fallback() -> None:
    """Manual registration shadows entry points; unregister restores fallback."""
    ep = _FakeEntryPoint("mkesh", lambda: _SimpleEcho("plugin"))
    registry: PluginRegistry[_EchoProvider] = PluginRegistry(
        expected_type=_EchoProvider,
        entry_points_loader=_make_loader((ep,)),
    )
    override = _SimpleEcho("manual")

    registry.register("mkesh", override)
    assert registry.get("mkesh") is override
    assert ep.load_count == 0

    registry.unregister("mkesh")
    assert registry.get("mkesh").echo("hi") == "plugin:hi"
    assert ep.load_count == 1

    with pytest.raises(ProviderNotFoundError, match="not manually registered"):
        registry.unregister("mkesh")


def test_duplicate_entry_point_and_type_mismatches() -> None:
    """Duplicate entry points and invalid provider types raise ConfigurationError."""
    dup_registry: PluginRegistry[_EchoProvider] = PluginRegistry(
        expected_type=_EchoProvider,
        entry_points_loader=_make_loader(
            (
                _FakeEntryPoint("dup", lambda: _SimpleEcho("a")),
                _FakeEntryPoint("dup", lambda: _SimpleEcho("b")),
            )
        ),
    )
    with pytest.raises(ConfigurationError, match="Multiple entry points"):
        dup_registry.get("dup")

    bad_non_callable = _FakeEntryPoint("bad", lambda: "not-a-provider")
    bad_factory = _FakeEntryPoint("bad_factory", lambda: lambda: "still-bad")
    type_registry: PluginRegistry[_EchoProvider] = PluginRegistry(
        expected_type=_EchoProvider,
        entry_points_loader=_make_loader((bad_non_callable, bad_factory)),
    )
    with pytest.raises(ConfigurationError, match="does not satisfy expected type"):
        type_registry.get("bad")
    with pytest.raises(ConfigurationError, match="does not satisfy expected type"):
        type_registry.get("bad_factory")


def test_missing_provider_and_clear() -> None:
    """Missing lookup includes available names; clear() drops cache and registrations."""
    ep = _FakeEntryPoint("ep_one", lambda: _SimpleEcho("ep"))
    registry: PluginRegistry[_EchoProvider] = PluginRegistry(
        expected_type=_EchoProvider,
        entry_points_loader=_make_loader((ep,)),
    )
    registry.register("manual_one", _SimpleEcho("manual"))

    with pytest.raises(ProviderNotFoundError, match="not found") as exc_info:
        registry.get("unknown")
    assert exc_info.value.details["available"] == ("ep_one", "manual_one")

    assert registry.get("ep_one").echo("1") == "ep:1"
    assert ep.load_count == 1

    registry.clear()
    assert registry.list_names() == ("ep_one",)
    assert registry.get("ep_one").echo("2") == "ep:2"
    assert ep.load_count == 2
