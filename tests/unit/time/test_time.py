# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Unit tests for mozkit.time timezone helpers and clocks."""

from datetime import datetime, timedelta

import pytest

from mozkit.core.errors import ValidationError
from mozkit.time import (
    MAPUTO_TZ,
    UTC_TZ,
    Clock,
    FixedClock,
    SystemClock,
    is_aware,
    to_maputo,
    to_utc,
)


def test_timezone_helpers_and_naive_rejection() -> None:
    """Conversions enforce timezone awareness and preserve instants across UTC and UTC+2."""
    naive = datetime(2026, 12, 29, 10, 0)
    aware_utc = datetime(2026, 12, 29, 10, 0, tzinfo=UTC_TZ)

    assert is_aware(naive) is False
    assert is_aware(aware_utc) is True

    maputo = to_maputo(aware_utc)
    assert maputo.hour == 12
    assert maputo.utcoffset() == timedelta(hours=2)
    assert maputo.tzinfo == MAPUTO_TZ
    assert to_utc(maputo) == aware_utc

    with pytest.raises(ValidationError, match="timezone-aware") as exc_info:
        to_maputo(naive)
    assert exc_info.value.code == "naive_datetime"
    with pytest.raises(ValidationError, match="timezone-aware"):
        to_utc(naive)


def test_system_clock_offsets() -> None:
    """SystemClock conforms to Clock and returns UTC (+0) and Maputo (+2) timestamps."""
    clock = SystemClock()
    assert isinstance(clock, Clock)

    utc_now = clock.now_utc()
    local_now = clock.now_local()
    assert utc_now.utcoffset() == timedelta(0)
    assert local_now.utcoffset() == timedelta(hours=2)


def test_fixed_clock_determinism_advance_and_set_now() -> None:
    """FixedClock rejects naive datetimes and advances/resets deterministically."""
    initial = datetime(2026, 12, 29, 10, 0, tzinfo=MAPUTO_TZ)
    clock = FixedClock(initial)
    assert isinstance(clock, Clock)
    assert clock.now_utc() == datetime(2026, 12, 29, 8, 0, tzinfo=UTC_TZ)
    assert clock.now_local() == initial

    clock.advance(timedelta(minutes=90))
    assert clock.now_utc() == datetime(2026, 12, 29, 9, 30, tzinfo=UTC_TZ)
    assert clock.now_local().hour == 11
    assert clock.now_local().minute == 30

    replacement = datetime(2027, 1, 1, 0, 0, tzinfo=UTC_TZ)
    clock.set_now(replacement)
    assert clock.now_utc() == replacement
    assert clock.now_local().hour == 2

    with pytest.raises(ValidationError, match="timezone-aware"):
        FixedClock(datetime(2026, 1, 1, 0, 0))
    with pytest.raises(ValidationError, match="timezone-aware"):
        clock.set_now(datetime(2026, 1, 1, 0, 0))
