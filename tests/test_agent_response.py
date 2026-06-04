"""Tests for the agent's reply-text extraction.

With extended thinking enabled, the model's final message content is
[reasoningContent, text]. Only the text block may be sent to the lead — the
reasoning block must never leak into the SMS.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


class _Result:
    def __init__(self, message):
        self.message = message


def test_extract_skips_reasoning_block():
    """reasoningContent comes first; extraction must return the text block."""
    from apps.agents.lead_qualification.agent import _extract_reply_text

    result = _Result({
        "role": "assistant",
        "content": [
            {"reasoningContent": {"reasoningText": {"text": "Plan: defer to a human rep."}}},
            {"text": "Hi Jane! Happy to help — what would you like to know?"},
        ],
    })
    assert _extract_reply_text(result) == "Hi Jane! Happy to help — what would you like to know?"


def test_extract_plain_text():
    from apps.agents.lead_qualification.agent import _extract_reply_text

    result = _Result({"content": [{"text": "Hello there"}]})
    assert _extract_reply_text(result) == "Hello there"


def test_extract_no_message():
    from apps.agents.lead_qualification.agent import _extract_reply_text

    assert _extract_reply_text(_Result(None)) == ""


def test_extract_no_text_block():
    """Only a reasoning block, no text — return empty, never the reasoning."""
    from apps.agents.lead_qualification.agent import _extract_reply_text

    result = _Result({"content": [{"reasoningContent": {"reasoningText": {"text": "thinking..."}}}]})
    assert _extract_reply_text(result) == ""
