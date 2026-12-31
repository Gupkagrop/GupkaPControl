# Project Living State Tracker (TASK.md)

> [!NOTE]
> **Назначение файла:** Живой журнал состояния проекта для сквозной памяти между сессиями Antigravity и Codex. Обновляется после каждого завершённого этапа.

## 1. Project Health & Stage
- **Current Phase:** Milestone 1 — Харнесс, базовый Python-скаффолд и публикация репозитория
- **Status:** Готово к первому коммиту и публикации на GitHub
- **Last Updated:** 2026-12-31 19:50
- **Active Branch:** `main`

## 2. Completed Milestones
- **Интервью архитектуры (`/grill-me`):** зафиксированы стек, политики безопасности, локальные STT/TTS/LLM и отказ от Blood (`early pre-alpha`, экспериментальный Windows).

## 3. Active Task (Current Focus)
- **Feature:** Базовая структура `GupkaPControl`, строгая конфигурация, политика безопасности MCP, CLI, тесты, харнесс и публичный GitHub-репозиторий `Gupkagrop/GupkaPControl`.
- **Target Files:**
  - `pyproject.toml`, `.gitignore`, `.antigravityignore`, `.repomixignore`, `.env.example`, `LICENSE`
  - `src/gupka_pcontrol/__init__.py`, `config.py`, `safety.py`, `__main__.py`
  - `tests/test_config.py`, `tests/test_safety.py`, `tests/test_cli.py`
  - `AGENTS.md`, `TASK.md`, `README.md`, `docs/local-models.md`
- **Expected Outcome:** Зелёные `ruff`, `mypy --strict`, `pytest`, CLI smoke-тест и опубликованный публичный репозиторий `Gupkagrop/GupkaPControl` с MIT-лицензией.
- **Review Commit:** Первый коммит в `main` (незафиксированные проверки будут записаны перед коммитом).
- **Last Actual Check:** `uv sync --group dev`, `ruff check .`, `ruff format --check .`, `mypy src tests` (0 issues in 7 files), `pytest -q` (19 passed), CLI `--version` (`0.1.0`) и `--print-default-config` (OK, 2026-12-31).
- **Still to Verify:** Удалённые метаданные GitHub после публикации (`gh repo view`).
- **Verification Plan:** `uv sync --group dev; uv run ruff check .; uv run ruff format --check .; uv run mypy src tests; uv run pytest -q; uv run gupka-pcontrol --version`

## 4. Next Immediate Steps (Backlog)
- [ ] Milestone 2: OpenAI-совместимый LLM-клиент (`GET /models`, тестовый запрос, системный промпт, режимы `chat` / `pc_control`, tool-calling loop).
- [ ] Milestone 3: MCP-клиент (`uvx windows-mcp` + пользовательские MCP-серверы), подключённый через `safety.classify_tool_action` и Kill-Switch.
- [ ] Milestone 4: Голосовой контур (Push-to-Talk, `sounddevice`, `tinyasr-kit` STT, `supertonic` и внешний `/v1/audio/speech` TTS).
- [ ] Milestone 5: Плавающий мини-оверлей `PySide6` + системный трей + окно настроек (проверка живого запуска).

## 5. Architectural Decisions & Blockers
- **Decisions Log:**
  - `2026-12-31`: **Python + `uv`** вместо `anomalyco/blood` (Blood в статусе `early pre-alpha`, Windows помечен как `Experimental`, нет готовых обёрток для ONNX/PySide6/MCP).
  - `2026-12-31`: **`cursortouch/Windows-MCP`** через `uvx windows-mcp` с `ANONYMIZED_TELEMETRY=false` вместо написания Win32/UIA с нуля.
  - `2026-12-31`: **Единый OpenAI-совместимый клиент (`openai`)** с профилями, подгрузкой `/models` и тестовым запросом.
  - `2026-12-31`: **Telegram TinyASR (`tinyasr-kit`) + Supertonic 3 (`supertonic`)** на CPU (без PyTorch, 8 ГБ VRAM свободны под `Qwen 3.5 9B Q4_K_M`) + внешний `/v1/audio/speech` TTS.
  - `2026-12-31`: **PySide6 мини-оверлей + трей + окно настроек**; умное подтверждение опасных команд и Kill-Switch (`escape`).
- **Known Blockers / Warnings:**
  - Зависимости `voice`, `mcp`, `llm`, `ui` намеренно вынесены в optional extras и будут ставиться по мере реализации Milestone 2–5.
