"""Registry of AI model providers and validation of pydantic-ai model identifiers."""

from dataclasses import dataclass

from pydantic_ai.models import parse_model_id
from pydantic_ai.providers import infer_provider_class

from minizen.exceptions import AIError


@dataclass(frozen=True)
class ProviderKey:
    """The single API-key credential a provider needs.

    Attributes:
        label: Human-readable prompt label (e.g. ``Gemini API key``).
        env_var: Environment variable the wizard writes the key to.
        alternatives: Other environment variables pydantic-ai also accepts for
            the same key.
    """

    label: str
    env_var: str
    alternatives: tuple[str, ...] = ()


_OPENAI_KEY = ProviderKey(label="OpenAI API key", env_var="OPENAI_API_KEY")

KNOWN_PROVIDER_KEYS: dict[str, ProviderKey] = {
    "anthropic": ProviderKey(label="Anthropic API key", env_var="ANTHROPIC_API_KEY"),
    "openai": _OPENAI_KEY,
    "openai-chat": _OPENAI_KEY,
    "openai-responses": _OPENAI_KEY,
    "google": ProviderKey(
        label="Gemini API key",
        env_var="GOOGLE_API_KEY",
        alternatives=("GEMINI_API_KEY",),
    ),
    "deepseek": ProviderKey(label="DeepSeek API key", env_var="DEEPSEEK_API_KEY"),
    "openrouter": ProviderKey(label="OpenRouter API key", env_var="OPENROUTER_API_KEY"),
    "xai": ProviderKey(label="xAI API key", env_var="XAI_API_KEY"),
    "mistral": ProviderKey(label="Mistral API key", env_var="MISTRAL_API_KEY"),
    "groq": ProviderKey(label="Groq API key", env_var="GROQ_API_KEY"),
    "cerebras": ProviderKey(label="Cerebras API key", env_var="CEREBRAS_API_KEY"),
    "cohere": ProviderKey(label="Cohere API key", env_var="CO_API_KEY"),
    "huggingface": ProviderKey(label="Hugging Face token", env_var="HF_TOKEN"),
    "together": ProviderKey(label="Together AI API key", env_var="TOGETHER_API_KEY"),
    "fireworks": ProviderKey(label="Fireworks AI API key", env_var="FIREWORKS_API_KEY"),
    "alibaba": ProviderKey(
        label="Alibaba Cloud API key",
        env_var="ALIBABA_API_KEY",
        alternatives=("DASHSCOPE_API_KEY",),
    ),
    "moonshotai": ProviderKey(
        label="Moonshot AI API key", env_var="MOONSHOTAI_API_KEY"
    ),
    "zai": ProviderKey(label="Z.AI API key", env_var="ZAI_API_KEY"),
}
"""Providers that need exactly one API key, keyed by pydantic-ai provider name."""

PROVIDER_EXTRAS: dict[str, str] = {
    "google": "google",
    "google-cloud": "google",
    "bedrock": "bedrock",
    "groq": "groq",
    "mistral": "mistral",
    "cohere": "cohere",
    "huggingface": "huggingface",
    "xai": "xai",
}
"""Minizen optional extra that installs each native provider's SDK."""


def resolve_provider(*, model: str) -> str:
    """Validate a pydantic-ai model identifier and return its provider name.

    Args:
        model: pydantic-ai model identifier (e.g. ``google:gemini-3-flash``).

    Returns:
        The provider part of the identifier (e.g. ``google``).

    Raises:
        AIError: If the provider is unknown to pydantic-ai, or its SDK is not
            installed (the message names the minizen extra to install when known).
    """
    provider, _ = parse_model_id(model)
    if provider is None:
        msg = f"Unknown model provider: {model}"
        raise AIError(msg)
    try:
        infer_provider_class(provider)
    except ValueError as exc:
        msg = f"Unknown model provider: {provider}"
        raise AIError(msg) from exc
    except ImportError as exc:
        extra = PROVIDER_EXTRAS.get(provider)
        if extra is None:
            raise AIError(str(exc)) from exc
        msg = (
            f"The {provider} provider needs extra packages. "
            f"Install them with: uv tool install 'minizen[{extra}]'"
        )
        raise AIError(msg) from exc
    return provider
