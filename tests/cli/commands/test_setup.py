import tomllib
from typing import TYPE_CHECKING

from typer.testing import CliRunner

from minizen.cli import app

if TYPE_CHECKING:
    from pathlib import Path

    import pytest
    from pytest_mock import MockerFixture

_INTERACTIVE_INPUT = (
    "\n"  # model (default: anthropic:claude-haiku-5-5)
    "\n"  # top_n (default: 10)
    "\n"  # interests (skip)
    "\n"  # avoid (skip)
    "\n"  # smtp host (default: smtp.gmail.com)
    "\n"  # smtp port (default: 587)
    "from@example.com\n"
    "to@example.com\n"
    "email-user\n"
    "email-password\n"
    "miniflux-api-key\n"
    "anthropic-api-key\n"
)


def test_setup_creates_config_file(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_INTERACTIVE_INPUT,
    )

    # assert
    assert result.exit_code == 0
    assert config_path.exists()


def test_setup_writes_correct_toml(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_INTERACTIVE_INPUT,
    )

    # assert
    with config_path.open("rb") as f:
        data = tomllib.load(f)
    assert data["email"]["smtp_host"] == "smtp.gmail.com"
    assert data["email"]["smtp_port"] == 587
    assert data["email"]["from_addr"] == "from@example.com"
    assert data["email"]["to_addr"] == "to@example.com"
    assert data["ai"]["model"] == "anthropic:claude-haiku-5-5"
    assert data["ai"]["top_n"] == 10


def test_setup_accepts_custom_ai_values(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=(
            "openai:gpt-4o\n"
            "10\n"
            "\n"  # interests (skip)
            "\n"  # avoid (skip)
            "\n"  # smtp host (default)
            "\n"  # smtp port (default)
            "from@example.com\n"
            "to@example.com\n"
            "email-user\n"
            "email-password\n"
            "miniflux-api-key\n"
            "openai-api-key\n"
        ),
    )

    # assert
    with config_path.open("rb") as f:
        data = tomllib.load(f)
    assert data["ai"]["model"] == "openai:gpt-4o"
    assert data["ai"]["top_n"] == 10


def test_setup_writes_env_file(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_INTERACTIVE_INPUT,
    )

    # assert
    env_path = tmp_path / ".env"
    assert env_path.exists()
    content = env_path.read_text()
    assert 'MINIFLUX_API_KEY="miniflux-api-key"' in content
    assert 'ANTHROPIC_API_KEY="anthropic-api-key"' in content
    assert 'MINIZEN_EMAIL_USERNAME="email-user"' in content
    assert 'MINIZEN_EMAIL_PASSWORD="email-password"' in content


def test_setup_creates_parent_directories(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "nested" / "dir" / "config.toml"
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_INTERACTIVE_INPUT,
    )

    # assert
    assert result.exit_code == 0
    assert config_path.exists()


def test_setup_non_interactive_writes_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    monkeypatch.setenv("MINIFLUX_API_KEY", "mf-key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "ant-key")
    monkeypatch.setenv("MINIZEN_EMAIL_USERNAME", "user")
    monkeypatch.setenv("MINIZEN_EMAIL_PASSWORD", "pass")
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--from-addr",
            "from@example.com",
            "--to-addr",
            "to@example.com",
        ],
    )

    # assert
    assert result.exit_code == 0
    with config_path.open("rb") as f:
        data = tomllib.load(f)
    assert data["email"]["from_addr"] == "from@example.com"
    assert data["email"]["to_addr"] == "to@example.com"
    assert data["email"]["smtp_host"] == "smtp.gmail.com"
    assert data["ai"]["model"] == "anthropic:claude-haiku-5-5"


def test_setup_non_interactive_fails_without_from_addr(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    monkeypatch.setenv("MINIFLUX_API_KEY", "mf-key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "ant-key")
    monkeypatch.setenv("MINIZEN_EMAIL_USERNAME", "user")
    monkeypatch.setenv("MINIZEN_EMAIL_PASSWORD", "pass")
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--to-addr",
            "to@example.com",
        ],
    )

    # assert
    assert result.exit_code != 0


def test_setup_non_interactive_fails_without_to_addr(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    monkeypatch.setenv("MINIFLUX_API_KEY", "mf-key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "ant-key")
    monkeypatch.setenv("MINIZEN_EMAIL_USERNAME", "user")
    monkeypatch.setenv("MINIZEN_EMAIL_PASSWORD", "pass")
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--from-addr",
            "from@example.com",
        ],
    )

    # assert
    assert result.exit_code != 0


def test_setup_non_interactive_fails_when_env_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    monkeypatch.delenv("MINIFLUX_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("MINIZEN_EMAIL_USERNAME", raising=False)
    monkeypatch.delenv("MINIZEN_EMAIL_PASSWORD", raising=False)
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--from-addr",
            "from@example.com",
            "--to-addr",
            "to@example.com",
        ],
    )

    # assert
    assert result.exit_code != 0


def test_setup_writes_openai_key_for_openai_model(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=(
            "openai:gpt-4o\n"
            "\n"
            "\n"  # interests (skip)
            "\n"  # avoid (skip)
            "\n"
            "\n"
            "from@example.com\n"
            "to@example.com\n"
            "email-user\n"
            "email-password\n"
            "miniflux-api-key\n"
            "openai-api-key\n"
        ),
    )

    # assert
    env_path = tmp_path / ".env"
    content = env_path.read_text()
    assert 'OPENAI_API_KEY="openai-api-key"' in content
    assert "ANTHROPIC_API_KEY" not in content


def test_setup_interactive_exits_on_unknown_model_provider(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input="unknown:some-model\n",
    )

    # assert
    assert result.exit_code != 0
    assert "Unknown model provider" in result.output
    assert not config_path.exists()


def test_setup_non_interactive_accepts_openai_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    monkeypatch.setenv("MINIFLUX_API_KEY", "mf-key")
    monkeypatch.setenv("OPENAI_API_KEY", "oai-key")
    monkeypatch.setenv("MINIZEN_EMAIL_USERNAME", "user")
    monkeypatch.setenv("MINIZEN_EMAIL_PASSWORD", "pass")
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--from-addr",
            "from@example.com",
            "--to-addr",
            "to@example.com",
            "--model",
            "openai:gpt-4o",
        ],
    )

    # assert
    assert result.exit_code == 0


def test_setup_non_interactive_fails_with_unknown_model_provider(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    monkeypatch.setenv("MINIFLUX_API_KEY", "mf-key")
    monkeypatch.setenv("MINIZEN_EMAIL_USERNAME", "user")
    monkeypatch.setenv("MINIZEN_EMAIL_PASSWORD", "pass")
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--from-addr",
            "from@example.com",
            "--to-addr",
            "to@example.com",
            "--model",
            "unknown:some-model",
        ],
    )

    # assert
    assert result.exit_code != 0
    assert "Unknown model provider" in result.output


def test_setup_sets_env_file_permissions(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_INTERACTIVE_INPUT,
    )

    # assert
    env_path = tmp_path / ".env"
    assert env_path.stat().st_mode & 0o777 == 0o600


def test_setup_writes_miniflux_section(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_INTERACTIVE_INPUT,
    )

    # assert
    with config_path.open("rb") as f:
        data = tomllib.load(f)
    assert data["miniflux"]["url"] == "https://reader.miniflux.app"


def test_setup_uses_default_config_path(mocker: MockerFixture) -> None:
    # arrange
    mock_write = mocker.patch("minizen.cli.commands.setup.Path.write_bytes")
    mocker.patch("minizen.cli.commands.setup.Path.mkdir")
    mocker.patch("minizen.cli.commands.setup._write_secret_file")
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup"],
        input=_INTERACTIVE_INPUT,
    )

    # assert
    mock_write.assert_called_once()


def test_setup_quotes_env_values_with_special_chars(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=(
            "\n"  # model (default)
            "\n"  # top_n (default)
            "\n"  # interests (skip)
            "\n"  # avoid (skip)
            "\n"  # smtp host (default)
            "\n"  # smtp port (default)
            "from@example.com\n"
            "to@example.com\n"
            "email-user\n"
            'p@ss"word\n'
            "miniflux-api-key\n"
            "anthropic-api-key\n"
        ),
    )

    # assert
    env_path = tmp_path / ".env"
    content = env_path.read_text()
    assert r'MINIZEN_EMAIL_PASSWORD="p@ss\"word"' in content


def test_setup_interactive_writes_interests_and_avoid(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=(
            "\n"  # model (default)
            "\n"  # top_n (default)
            "Rust, AI safety\n"
            "sports, crypto\n"
            "\n"  # smtp host (default)
            "\n"  # smtp port (default)
            "from@example.com\n"
            "to@example.com\n"
            "email-user\n"
            "email-password\n"
            "miniflux-api-key\n"
            "anthropic-api-key\n"
        ),
    )

    # assert
    with config_path.open("rb") as f:
        data = tomllib.load(f)
    assert data["ai"]["interests"] == ["Rust", "AI safety"]
    assert data["ai"]["avoid"] == ["sports", "crypto"]


def test_setup_interactive_skipped_interests_omitted_from_config(
    tmp_path: Path,
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_INTERACTIVE_INPUT,
    )

    # assert
    with config_path.open("rb") as f:
        data = tomllib.load(f)
    assert "interests" not in data["ai"]
    assert "avoid" not in data["ai"]


def test_setup_non_interactive_writes_interests_and_avoid(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    monkeypatch.setenv("MINIFLUX_API_KEY", "mf-key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "ant-key")
    monkeypatch.setenv("MINIZEN_EMAIL_USERNAME", "user")
    monkeypatch.setenv("MINIZEN_EMAIL_PASSWORD", "pass")
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--from-addr",
            "from@example.com",
            "--to-addr",
            "to@example.com",
            "--interests",
            "Rust,AI safety",
            "--avoid",
            "sports,crypto",
        ],
    )

    # assert
    assert result.exit_code == 0
    with config_path.open("rb") as f:
        data = tomllib.load(f)
    assert data["ai"]["interests"] == ["Rust", "AI safety"]
    assert data["ai"]["avoid"] == ["sports", "crypto"]


def _interactive_input(*, model: str, ai_lines: str) -> str:
    return (
        f"{model}\n"
        "\n"  # top_n
        "\n"  # interests
        "\n"  # avoid
        "\n"  # smtp host
        "\n"  # smtp port
        "from@example.com\n"
        "to@example.com\n"
        "email-user\n"
        "email-password\n"
        "miniflux-api-key\n"
        f"{ai_lines}"
    )


def test_setup_writes_gemini_key_for_google_model(
    tmp_path: Path, mocker: MockerFixture
) -> None:
    # arrange
    mocker.patch("minizen.ai.providers.infer_provider_class")
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_interactive_input(model="google:gemini-x", ai_lines="gem-key\n"),
    )

    # assert
    assert result.exit_code == 0
    assert 'GOOGLE_API_KEY="gem-key"' in (tmp_path / ".env").read_text()


def test_setup_prompts_generic_credentials_for_unlisted_provider(
    tmp_path: Path,
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_interactive_input(
            model="ollama:llama3",
            ai_lines="OLLAMA_BASE_URL\nhttp://host:11434/v1\n\n",
        ),
    )

    # assert
    assert result.exit_code == 0
    assert "No built-in credential prompt for 'ollama'" in result.output
    content = (tmp_path / ".env").read_text()
    assert 'OLLAMA_BASE_URL="http://host:11434/v1"' in content


def test_setup_generic_credentials_allows_none(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_interactive_input(model="ollama:llama3", ai_lines="\n"),
    )

    # assert
    assert result.exit_code == 0
    assert (tmp_path / ".env").read_text() == (
        'MINIFLUX_API_KEY="miniflux-api-key"\n'
        'MINIZEN_EMAIL_USERNAME="email-user"\n'
        'MINIZEN_EMAIL_PASSWORD="email-password"\n'
    )


def test_setup_generic_credentials_reprompts_on_invalid_name(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_interactive_input(
            model="ollama:llama3",
            ai_lines="my key\nOLLAMA_API_KEY\nk\n\n",
        ),
    )

    # assert
    assert result.exit_code == 0
    assert "Invalid env var name: my key" in result.output
    content = (tmp_path / ".env").read_text()
    assert 'OLLAMA_API_KEY="k"' in content
    assert "my key" not in content


def test_setup_generic_credentials_quotes_special_characters(tmp_path: Path) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        ["setup", "--config", str(config_path)],
        input=_interactive_input(
            model="ollama:llama3",
            ai_lines='OLLAMA_API_KEY\na"b\\c\n\n',
        ),
    )

    # assert
    assert result.exit_code == 0
    assert 'OLLAMA_API_KEY="a\\"b\\\\c"' in (tmp_path / ".env").read_text()


def test_setup_non_interactive_accepts_unlisted_provider_without_ai_env(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # arrange
    config_path = tmp_path / "config.toml"
    monkeypatch.setenv("MINIFLUX_API_KEY", "mf-key")
    monkeypatch.setenv("MINIZEN_EMAIL_USERNAME", "user")
    monkeypatch.setenv("MINIZEN_EMAIL_PASSWORD", "pass")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--from-addr",
            "from@example.com",
            "--to-addr",
            "to@example.com",
            "--model",
            "ollama:llama3",
        ],
    )

    # assert
    assert result.exit_code == 0
    assert config_path.exists()


def test_setup_non_interactive_requires_table_provider_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    # arrange
    mocker.patch("minizen.ai.providers.infer_provider_class")
    config_path = tmp_path / "config.toml"
    monkeypatch.setenv("MINIFLUX_API_KEY", "mf-key")
    monkeypatch.setenv("MINIZEN_EMAIL_USERNAME", "user")
    monkeypatch.setenv("MINIZEN_EMAIL_PASSWORD", "pass")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--from-addr",
            "from@example.com",
            "--to-addr",
            "to@example.com",
            "--model",
            "google:gemini-x",
        ],
    )

    # assert
    assert result.exit_code == 1
    assert "environment variable GOOGLE_API_KEY is not set" in result.output


def test_setup_non_interactive_accepts_alternative_provider_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    # arrange
    mocker.patch("minizen.ai.providers.infer_provider_class")
    config_path = tmp_path / "config.toml"
    monkeypatch.setenv("MINIFLUX_API_KEY", "mf-key")
    monkeypatch.setenv("MINIZEN_EMAIL_USERNAME", "user")
    monkeypatch.setenv("MINIZEN_EMAIL_PASSWORD", "pass")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "gem-key")
    runner = CliRunner()

    # act
    result = runner.invoke(
        app,
        [
            "setup",
            "--no-interactive",
            "--config",
            str(config_path),
            "--from-addr",
            "from@example.com",
            "--to-addr",
            "to@example.com",
            "--model",
            "google:gemini-x",
        ],
    )

    # assert
    assert result.exit_code == 0
