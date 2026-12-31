# Project Operational Guidelines (AGENTS.md)

> [!NOTE]
> **Назначение файла:** Компактная проектно-архитектурная карта ($\le 80$ строк) для Antigravity и Codex: команды проверок, границы слоёв, документация и правила Windows/Python.

## 1. Project & Stack
- **Project:** `GupkaPControl` — локальный голосовой ИИ-ассистент для управления Windows-ПК и диалога.
- **Platform & Stack:** Windows 10/11, Python `>=3.12`, `uv`, Pydantic v2, `hatchling`.
- **Optional Extras:** `llm` (`openai`), `mcp` (`mcp` + `uvx windows-mcp`), `voice` (`tinyasr-kit`, `supertonic`, `sounddevice`, `pynput`), `ui` (`PySide6`).

## 2. Exact Commands (Deterministic Sensors)
- **Install (dev):** `uv sync --group dev`
- **Install (full planned runtime):** `uv sync --group dev --all-extras`
- **Lint:** `uv run ruff check .`
- **Format Check:** `uv run ruff format --check .`
- **Typecheck (strict):** `uv run mypy src tests`
- **Targeted Test:** `uv run pytest tests/test_safety.py -x -q`
- **Full Test Suite:** `uv run pytest -q`
- **CLI Smoke Check:** `uv run gupka-pcontrol --version` and `uv run gupka-pcontrol --print-default-config`

## 3. Architecture Boundaries & Docs Map
- **Layers (forward-only):** `ui -> services -> core (config, safety)`. No reverse imports.
- **Current Modules:** `src/gupka_pcontrol/config.py`, `src/gupka_pcontrol/safety.py`, `src/gupka_pcontrol/__main__.py`.
- **Docs & State:** [TASK.md](TASK.md), [docs/local-models.md](docs/local-models.md), [README.md](README.md).

## 4. Session Orientation
1. Run `git status` and `git log -n 5 --oneline`.
2. Read `TASK.md` in the repository root.
3. Use targeted search (`git grep` / `rg` / `Select-String`) and sliced reads.

## 5. Gotchas, Ratchet & Do-Not-Touch
- **Encoding:** Always write UTF-8 without BOM and LF line endings on Windows.
- **Telemetry Off:** Default `windows-mcp` config MUST keep `ANONYMIZED_TELEMETRY=false`.
- **Windows STT Wheel:** Use `tinyasr-kit` (has `win_amd64` wheel), not `tinyasr`.
- **Secrets:** Never store API keys in JSON configs; store only env var names (`api_key_env`, `external_api_key_env`).
- **PowerShell 5.1:** Do not use `&&`/`||`; separate commands with `;` and pass Cyrillic/emoji to `gh` via Node/UTF-8.
- **Do-Not-Touch:** `.env`, `config.local.json`, `models/`, `.venv/` (never commit).

## 6. Pre-Commit Gate
- Never weaken failing test assertions.
- Run `ruff check`, `ruff format --check`, `mypy src tests`, `pytest -q`, and CLI smoke check.
- Update `TASK.md` and write Russian Conventional Commits (`feat: ...`, `fix: ...`, `chore: ...`).
