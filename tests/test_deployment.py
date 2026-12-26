from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dockerfile_has_a_builder_and_separate_non_root_runtimes():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "FROM python:3.11-slim AS builder" in dockerfile
    assert "FROM python:3.11-slim AS api" in dockerfile
    assert "FROM python:3.11-slim AS ui" in dockerfile
    assert dockerfile.count("COPY --from=builder /opt/venv /opt/venv") == 2
    assert dockerfile.count("--uid 10001") == 2
    assert dockerfile.count("USER appuser") == 2
    assert '"0.0.0.0"' in dockerfile
    assert "HEALTHCHECK" in dockerfile


def test_compose_generates_model_before_api_and_mounts_read_only():
    compose = (ROOT / "compose.yaml").read_text(encoding="utf-8")
    assert "model-init:" in compose
    assert "service_completed_successfully" in compose
    assert "./models:/models:ro" in compose
    assert "condition: service_healthy" in compose
    assert "API_URL: http://api:8000" in compose
    assert 'profiles: ["rag"]' in compose
    assert 'profiles: ["tracking"]' in compose


def test_env_example_has_only_non_secret_runtime_settings():
    example = (ROOT / ".env.example").read_text(encoding="utf-8")
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    for name in ("API_HOST_PORT", "UI_HOST_PORT", "MLFLOW_HOST_PORT"):
        assert f"{name}=" in example
    assert "API_KEY=" not in example
    assert ".env" in gitignore

