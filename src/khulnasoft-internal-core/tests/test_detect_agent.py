"""Tests for coding-agent environment detection."""

import pytest

from khulnasoft._internal.core.detect_agent import detect_agent_name


@pytest.mark.parametrize(
    ("environ", "expected"),
    [
        ({}, None),
        ({"AI_AGENT": "custom-agent"}, "custom-agent"),
        ({"AI_AGENT": "  "}, None),
        ({"AI_AGENT": "github-copilot-cli"}, "github-copilot"),
        ({"AI_AGENT": "github-copilot"}, "github-copilot"),
        ({"CURSOR_TRACE_ID": "trace"}, "cursor"),
        ({"CURSOR_AGENT": "1"}, "cursor-cli"),
        ({"CURSOR_EXTENSION_HOST_ROLE": "agent-exec"}, "cursor-cli"),
        ({"GEMINI_CLI": "1"}, "gemini"),
        ({"CODEX_SANDBOX": "seatbelt"}, "codex"),
        ({"CODEX_CI": "1"}, "codex"),
        ({"CODEX_THREAD_ID": "thread"}, "codex"),
        ({"ANTIGRAVITY_AGENT": "1"}, "antigravity"),
        ({"AUGMENT_AGENT": "1"}, "augment-cli"),
        ({"OPENCODE_CLIENT": "1"}, "opencode"),
        ({"CLAUDECODE": "1"}, "claude"),
        ({"CLAUDE_CODE": "1"}, "claude"),
        ({"CLAUDECODE": "1", "CLAUDE_CODE_IS_COWORK": "1"}, "cowork"),
        ({"REPL_ID": "repl"}, "replit"),
        ({"COPILOT_MODEL": "gpt"}, "github-copilot"),
        ({"COPILOT_ALLOW_ALL": "1"}, "github-copilot"),
        ({"COPILOT_GITHUB_TOKEN": "token"}, "github-copilot"),
        ({"AI_AGENT": "declared", "CURSOR_AGENT": "1"}, "declared"),
    ],
)
def test_detect_agent_name(environ: dict[str, str], expected: str | None) -> None:
    assert detect_agent_name(environ) == expected
