"""Defensive parsing for JSON responses from OpenAI-compatible chat APIs."""

from __future__ import annotations

import json
from typing import Any


def _content_text(raw: Any) -> str:
    if isinstance(raw, str):
        return raw
    if isinstance(raw, list):
        parts: list[str] = []
        for part in raw:
            if isinstance(part, dict):
                text = part.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "".join(parts)
    raise ValueError("LLM response content must be text or a list of text blocks")


def _first_json_object(text: str) -> dict[str, Any]:
    """Extract the first complete JSON object, respecting quoted braces."""
    start = text.find("{")
    while start != -1:
        depth = 0
        in_string = False
        escaped = False
        for index in range(start, len(text)):
            char = text[index]
            if in_string:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
                continue
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    candidate = text[start:index + 1]
                    try:
                        value = json.loads(candidate)
                    except json.JSONDecodeError:
                        break
                    if isinstance(value, dict):
                        return value
                    break
        start = text.find("{", start + 1)
    raise ValueError("No valid JSON object found in LLM response")


def parse_llm_json(raw: Any) -> dict[str, Any]:
    """Parse a JSON object from plain, fenced, or lightly prefaced model output."""
    text = _content_text(raw).strip().lstrip("\\ufeff")
    if not text:
        raise ValueError("LLM response content is empty")

    fence = chr(96) * 3
    if text.startswith(fence):
        first_newline = text.find("\\n")
        if first_newline != -1:
            text = text[first_newline + 1:]
        if text.rstrip().endswith(fence):
            text = text.rstrip()[:-len(fence)].rstrip()

    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        return _first_json_object(text)

    if not isinstance(value, dict):
        raise ValueError("LLM response JSON must be an object")
    return value
