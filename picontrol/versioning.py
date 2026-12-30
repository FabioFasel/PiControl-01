"""Shared semantic version parsing and pre-release channel rules."""
from __future__ import annotations

import re


_PRERELEASE = re.compile(
    r"^(?P<core>[0-9]+(?:\.[0-9]+)*)(?:-(?P<label>alpha|beta|rc|dev)(?:[.-](?P<number>[0-9]+))?)?$",
    re.IGNORECASE,
)


def parse_version(value: str) -> tuple[int, ...]:
    """Sort semantic PiControl versions, including numbered alpha/beta builds."""
    text = str(value or "").strip()
    if text.lower().startswith("v"):
        text = text[1:]
    match = _PRERELEASE.fullmatch(text)
    if not match:
        numbers = re.findall(r"\d+", text)
        core = tuple(int(number) for number in numbers[:3])
        core += (0,) * (3 - len(core))
        return core + (1, 0, 0)

    core = tuple(int(number) for number in match.group("core").split("."))
    label = (match.group("label") or "").lower()
    if not label:
        return core + (1, 0, 0)
    rank = {"dev": 0, "alpha": 1, "beta": 2, "rc": 3}[label]
    return core + (0, rank, int(match.group("number") or 0))


def is_test_release(version: str) -> bool:
    """True only for alpha/beta tags, optionally followed by a numeric build suffix."""
    text = str(version or "").strip().lower()
    if text.startswith("v"):
        text = text[1:]
    return bool(re.search(r"-(?:alpha|beta)(?:[.-][0-9]+)?$", text))


def release_matches_channel(version: str, prerelease: bool, channel: str) -> bool:
    """Keep every pre-release out of the stable channel, including required-tag checks."""
    is_test = is_test_release(version)
    if prerelease and not is_test:
        return False
    if not prerelease and is_test:
        return False
    return not prerelease or str(channel).lower() == "beta"
