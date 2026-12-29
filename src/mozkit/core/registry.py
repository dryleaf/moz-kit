# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Generic plugin registry with lazy entry-point discovery."""

from __future__ import annotations

import importlib.metadata
from collections.abc import Callable, Sequence
from typing import Generic, Protocol, TypeVar, cast

from mozkit.core.constants import DEFAULT_PROVIDER_GROUP
from mozkit.core.errors import ConfigurationError, ProviderNotFoundError

T = TypeVar("T")

__all__ = ["EntryPointLike", "PluginRegistry"]


class EntryPointLike(Protocol):
    """Minimal structural protocol matching ``importlib.metadata.EntryPoint``."""

    @property
    def name(self) -> str:
        """Entry-point registration name."""
        ...

    def load(self) -> object:
        """Import and return the registered target object."""
        ...


def _default_entry_points_loader(group: str) -> Sequence[EntryPointLike]:
    return tuple(importlib.metadata.entry_points(group=group))


def _validate_name(name: str) -> str:
    if not name or name != name.strip():
        raise ConfigurationError(
            "Provider name must be non-empty without surrounding whitespace.",
            code="invalid_provider_name",
            details={"provider": name},
        )
    return name


class PluginRegistry(Generic[T]):
    """Registry supporting manual registrations and lazy entry-point plugins.

    Entry-point plugin contract (when ``expected_type`` is provided):
    - If the loaded entry-point object is already an instance of ``expected_type``,
      it is cached and returned directly.
    - Otherwise, if the loaded object is callable, it is invoked as a zero-argument
      factory and the returned value is validated against ``expected_type``.

    When ``expected_type`` is ``None``, loaded entry-point objects are returned as-is
    (without invoking callables) so callable plugins are preserved safely.
    """

    def __init__(
        self,
        *,
        entry_point_group: str = DEFAULT_PROVIDER_GROUP,
        expected_type: type[T] | None = None,
        entry_points_loader: Callable[[str], Sequence[EntryPointLike]] | None = None,
    ) -> None:
        if not entry_point_group or entry_point_group != entry_point_group.strip():
            raise ConfigurationError(
                "Entry-point group must be non-empty without surrounding whitespace.",
                code="invalid_entry_point_group",
                details={"group": entry_point_group},
            )
        self._entry_point_group = entry_point_group
        self._expected_type = expected_type
        self._entry_points_loader = entry_points_loader or _default_entry_points_loader
        self._manual_instances: dict[str, T] = {}
        self._factories: dict[str, Callable[[], T]] = {}
        self._entry_point_cache: dict[str, T] = {}

    @property
    def entry_point_group(self) -> str:
        """Return the entry-point group name used for lazy discovery."""
        return self._entry_point_group

    def _validate_instance(self, name: str, candidate: object) -> T:
        if self._expected_type is not None and not isinstance(candidate, self._expected_type):
            raise ConfigurationError(
                f"Provider {name!r} does not satisfy expected type {self._expected_type.__name__}.",
                code="invalid_provider_type",
                details={
                    "provider": name,
                    "expected_type": self._expected_type.__name__,
                    "actual_type": type(candidate).__name__,
                },
            )
        return cast(T, candidate)

    def _assert_not_registered(self, name: str, *, overwrite: bool) -> None:
        if not overwrite and (name in self._manual_instances or name in self._factories):
            raise ConfigurationError(
                f"Provider {name!r} is already registered.",
                code="provider_already_registered",
                details={"provider": name},
            )

    def _load_entry_point(self, name: str) -> T | None:
        matches = [
            ep for ep in self._entry_points_loader(self._entry_point_group) if ep.name == name
        ]
        if not matches:
            return None
        if len(matches) > 1:
            raise ConfigurationError(
                f"Multiple entry points named {name!r} found in group {self._entry_point_group!r}.",
                code="duplicate_entry_point",
                details={"provider": name, "group": self._entry_point_group, "count": len(matches)},
            )
        loaded = matches[0].load()
        if (
            self._expected_type is not None
            and not isinstance(loaded, self._expected_type)
            and callable(loaded)
        ):
            loaded = loaded()
        instance = self._validate_instance(name, loaded)
        self._entry_point_cache[name] = instance
        return instance

    def register(self, name: str, provider: T, *, overwrite: bool = False) -> None:
        """Manually register a provider instance."""
        validated_name = _validate_name(name)
        self._assert_not_registered(validated_name, overwrite=overwrite)
        validated_provider = self._validate_instance(validated_name, provider)
        self._factories.pop(validated_name, None)
        self._entry_point_cache.pop(validated_name, None)
        self._manual_instances[validated_name] = validated_provider

    def register_factory(
        self,
        name: str,
        factory: Callable[[], T],
        *,
        overwrite: bool = False,
    ) -> None:
        """Register a lazy zero-argument factory instantiated on first ``get``."""
        validated_name = _validate_name(name)
        self._assert_not_registered(validated_name, overwrite=overwrite)
        self._manual_instances.pop(validated_name, None)
        self._entry_point_cache.pop(validated_name, None)
        self._factories[validated_name] = factory

    def get(self, name: str) -> T:
        """Retrieve a provider by name, loading entry points lazily if needed."""
        validated_name = _validate_name(name)
        if validated_name in self._manual_instances:
            return self._manual_instances[validated_name]
        if validated_name in self._factories:
            instance = self._validate_instance(validated_name, self._factories[validated_name]())
            self._manual_instances[validated_name] = instance
            del self._factories[validated_name]
            return instance
        if validated_name in self._entry_point_cache:
            return self._entry_point_cache[validated_name]

        discovered = self._load_entry_point(validated_name)
        if discovered is not None:
            return discovered

        available = self.list_names()
        raise ProviderNotFoundError(
            f"Provider {validated_name!r} not found in group {self._entry_point_group!r}.",
            provider=validated_name,
            details={
                "provider": validated_name,
                "group": self._entry_point_group,
                "available": available,
            },
        )

    def has(self, name: str) -> bool:
        """Return whether ``name`` exists without eagerly loading entry points."""
        if name in self._manual_instances or name in self._factories:
            return True
        if name in self._entry_point_cache:
            return True
        return any(ep.name == name for ep in self._entry_points_loader(self._entry_point_group))

    def list_names(self) -> tuple[str, ...]:
        """Return sorted unique provider names without eagerly loading entry points."""
        names = set(self._manual_instances) | set(self._factories) | set(self._entry_point_cache)
        names.update(ep.name for ep in self._entry_points_loader(self._entry_point_group))
        return tuple(sorted(names))

    def unregister(self, name: str) -> None:
        """Remove a manual instance or factory registration by name."""
        removed_instance = self._manual_instances.pop(name, None) is not None
        removed_factory = self._factories.pop(name, None) is not None
        if not (removed_instance or removed_factory):
            raise ProviderNotFoundError(
                f"Provider {name!r} is not manually registered.",
                provider=name,
                details={"provider": name, "group": self._entry_point_group},
            )

    def clear(self) -> None:
        """Clear all manual registrations and cached entry-point instances."""
        self._manual_instances.clear()
        self._factories.clear()
        self._entry_point_cache.clear()
