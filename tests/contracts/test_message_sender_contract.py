# Copyright (c) 2026 Josimar Lopes (@dryleaf)
# https://github.com/dryleaf/moz-kit

# SPDX-License-Identifier: MIT
# See LICENSE for details.

"""Contract tests executed against InMemoryMessageSender."""

from mozkit.notifications import InMemoryMessageSender
from tests.contracts.message_sender import assert_message_sender_contract


async def test_in_memory_message_sender_satisfies_contract() -> None:
    """InMemoryMessageSender passes the shared MessageSender contract suite."""
    await assert_message_sender_contract(InMemoryMessageSender())
