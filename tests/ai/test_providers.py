"""Tests for the AI provider registry."""

from typing import TYPE_CHECKING

import pytest

from minizen.ai.providers import KNOWN_PROVIDER_KEYS, ProviderKey, resolve_provider
from minizen.exceptions import AIError

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


def test_resolve_provider_returns_provider_name() -> None:
    # act
    result = resolve_provider(model="openai:gpt-4o")

    # assert
    assert result == "openai"


def test_resolve_provider_accepts_provider_outside_table() -> None:
    # act
    result = resolve_provider(model="ollama:llama3")

    # assert
    assert result == "ollama"


def test_resolve_provider_rejects_unknown_prefix() -> None:
    # act / assert
    with pytest.raises(AIError, match="Unknown model provider: foo"):
        resolve_provider(model="foo:bar")


def test_resolve_provider_rejects_model_without_prefix() -> None:
    # act / assert
    with pytest.raises(AIError, match="Unknown model provider: claude-haiku-5-5"):
        resolve_provider(model="claude-haiku-5-5")


def test_resolve_provider_names_extra_when_sdk_missing(mocker: MockerFixture) -> None:
    # arrange
    mocker.patch(
        "minizen.ai.providers.infer_provider_class",
        side_effect=ImportError("no google-genai"),
    )

    # act / assert
    with pytest.raises(AIError, match=r"uv tool install 'minizen\[google\]'"):
        resolve_provider(model="google:gemini-x")


def test_resolve_provider_reraises_sdk_message_when_no_extra_known(
    mocker: MockerFixture,
) -> None:
    # arrange
    mocker.patch(
        "minizen.ai.providers.infer_provider_class",
        side_effect=ImportError("no google-genai"),
    )

    # act / assert
    with pytest.raises(AIError, match="no google-genai"):
        resolve_provider(model="bedrock-mantle:x")


def test_known_provider_keys_maps_google_to_google_api_key() -> None:
    # act
    result = KNOWN_PROVIDER_KEYS["google"]

    # assert
    assert result == ProviderKey(
        label="Gemini API key",
        env_var="GOOGLE_API_KEY",
        alternatives=("GEMINI_API_KEY",),
    )
