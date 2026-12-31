<div align="center">

# 🎙️ GupkaPControl

**Локальный голосовой ИИ-ассистент для полноценного управления Windows-ПК и живого общения**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Windows 10/11](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D4?logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![uv](https://img.shields.io/badge/Tooling-uv-DE5FE9?logo=astral&logoColor=white)](https://docs.astral.sh/uv/)
[![Ruff](https://img.shields.io/badge/Code%20Style-Ruff-D7FF64?logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)

</div>

## О проекте и возможности

**GupkaPControl** объединяет локальное распознавание и синтез речи на CPU с подключением любых локальных и облачных OpenAI-совместимых LLM и управлением рабочим столом Windows через стандартный протокол **MCP**.

- **Управление Windows через MCP:** по умолчанию подключён [`cursortouch/Windows-MCP`](https://github.com/CursorTouch/Windows-MCP) (`uvx windows-mcp`, телеметрия выключена: `ANONYMIZED_TELEMETRY=false`), в конфиге можно добавлять и переключать любые MCP-серверы.
- **Локальный голосовой контур без PyTorch и VRAM:** Telegram **TinyASR** (`tinyasr-kit`, CPU) для STT и **Supertonic 3** (`supertonic`, 99M ONNX, CPU, `ru`) для TTS — плюс опциональный внешний OpenAI-совместимый TTS-провайдер (`/v1/audio/speech`).
- **Гибкие LLM-провайдеры:** единый OpenAI-совместимый формат (Ollama, LM Studio, llama.cpp, OpenAI, OpenRouter, DeepSeek, Groq и др.) с планом подгрузки списка моделей (`GET /models`) и тестового запроса прямо из настроек.
- **Два режима и персонализация:** переключение между `chat` (обычный диалог без кликов) и `pc_control` (выполнение задач через MCP), редактируемый системный промпт.
- **Безопасность:** автоматический пропуск обычных UI-действий и обязательное подтверждение потенциально опасных операций (`shell`, `powershell`, `delete`, `kill`, `shutdown` и т.д.), плюс экстренный Kill-Switch (`escape`).
- **Секреты вне JSON:** в конфигурации хранятся только имена переменных окружения (`GUPKA_LLM_API_KEY`, `GUPKA_TTS_API_KEY`), а не сами ключи.

## Стек и архитектура

Направления зависимостей: `ui -> services -> core (config, safety)` (без обратных импортов).

- **Ядро (реализовано в `0.1.0`):** Python `>=3.12`, `uv`, Pydantic v2, строгая типизация (`mypy --strict`), политика безопасности вызовов MCP и CLI.
- **Планируемые extras (`pyproject.toml`):** `llm` (`openai`), `mcp` (`mcp`), `voice` (`tinyasr-kit`, `supertonic`, `sounddevice`, `pynput`), `ui` (`PySide6` — компактный плавающий оверлей поверх окон, системный трей и окно настроек).

## Локальные модели

Актуальный подбор моделей на декабрь 2026 года под **Windows 11 + RTX 5050 Laptop (8 ГБ VRAM) + CPU** зафиксирован в [docs/local-models.md](docs/local-models.md):

- **STT (CPU):** Telegram TinyASR (`tinyasr-kit`, INT4 Zipformer, ~30–46 МБ / язык).
- **TTS (CPU):** Supertonic 3 (`supertonic`, 99M ONNX, ~400 МБ, русский `ru`) + внешний `/v1/audio/speech`.
- **LLM (8 ГБ VRAM):** Qwen 3.5 9B (`Q4_K_M`, ~6.6–7.0 ГБ VRAM) с сильным русским языком и tool-calling.

## Быстрый старт

```powershell
# Установка dev-окружения и зависимостей ядра
uv sync --group dev

# Проверка версии и вывод конфигурации по умолчанию
uv run gupka-pcontrol --version
uv run gupka-pcontrol --print-default-config

# Линтер, форматирование, строгая проверка типов и тесты
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
uv run pytest -q
```

Для локальной настройки скопируйте `.env.example` в `.env` и заполните нужные ключи (если подключаете облачные провайдеры).

## Структура проекта

```text
GupkaPControl/
├── docs/
│   └── local-models.md       # Подбор локальных STT/TTS/LLM (8 ГБ VRAM + CPU)
├── src/gupka_pcontrol/
│   ├── __init__.py           # Версия пакета
│   ├── __main__.py           # CLI (--version, --print-default-config, --check-config)
│   ├── config.py             # Схемы Pydantic v2, дефолты и UTF-8 I/O
│   └── safety.py             # Классификатор опасных действий MCP
├── tests/
│   ├── test_cli.py
│   ├── test_config.py
│   └── test_safety.py
├── .env.example              # Шаблон переменных окружения
├── AGENTS.md                 # Карта репозитория и команды для ИИ-агентов
├── TASK.md                   # Живой трекер этапов и решений
├── LICENSE                   # MIT License
└── pyproject.toml            # Манифест пакета, extras и настройки сенсоров
```

## Дорожная карта

- [x] **Milestone 1:** Харнесс проекта, строгая конфигурация, политика безопасности MCP, CLI, тесты и публикация репозитория.
- [ ] **Milestone 2:** OpenAI-совместимый LLM-клиент (`GET /models`, тестовый запрос, системный промпт, `chat` / `pc_control`, tool-calling).
- [ ] **Milestone 3:** MCP-клиент (`uvx windows-mcp` + пользовательские серверы) с проверками безопасности и Kill-Switch.
- [ ] **Milestone 4:** Голосовой контур (Push-to-Talk, `tinyasr-kit` STT, `supertonic` / внешний TTS).
- [ ] **Milestone 5:** Плавающий мини-оверлей `PySide6`, системный трей и окно настроек.

## Лицензия

Проект распространяется под лицензией [MIT](LICENSE).
