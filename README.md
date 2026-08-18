# Песочница CI/CD: Python-сканер портов

[![CI](https://github.com/fnmzic/cicd-sandbox/actions/workflows/ci.yml/badge.svg)](https://github.com/fnmzic/cicd-sandbox/actions/workflows/ci.yml)

Учебный репозиторий, чтобы руками пройти путь **код → git → GitHub Actions → зелёная галочка → релиз**.

Репозиторий на GitHub: https://github.com/fnmzic/cicd-sandbox

Приложение намеренно простое: TCP-сканер портов на стандартной библиотеке `socket`. Сканируйте **только свои машины** или хосты, на которые у вас есть явное разрешение.

## Что такое CI и CD

```text
вы пишете код
        │
        ▼
   git push  ──────────────────────────────►  GitHub
                                                │
                    ┌───────────────────────────┴───────────────────────────┐
                    ▼                                                       ▼
              CI (этот репозиторий)                                  CD (этот репозиторий)
     .github/workflows/ci.yml                              .github/workflows/release.yml
     на каждый push и pull request                         только на git-тег v0.1.0, v0.2.0, ...
     линтер + тесты                                        сборка пакета + GitHub Release
```

- **CI (Continuous Integration)** — робот проверяет каждый коммит: стиль кода и тесты. Если проверка красная, изменения ещё не готовы.
- **CD (Continuous Delivery)** — робот собирает готовый артефакт (здесь: `.whl` и исходники) и публикует GitHub Release. Это доставка пакета, а не выкладка на прод-сервер.

Главная мысль: **CI/CD — это не программа, которую вы ставите на Windows**. Это YAML-файлы в репозитории плюс облачные машины GitHub, которые выполняют эти файлы.

## Что нужно установить (и чего не нужно)

| Где | Что | Зачем |
|-----|-----|--------|
| Ваш компьютер | [Git](https://git-scm.com/download/win) | коммиты и push |
| Ваш компьютер | [Python 3.12+](https://www.python.org/downloads/) | запуск приложения и тестов локально |
| Облако | аккаунт [GitHub](https://github.com) | хранение кода и бесплатный запуск Actions |
| Репозиторий | файлы `.github/workflows/*.yml` | рецепты пайплайнов |

**Не нужно ставить:** Jenkins, GitLab Runner, Docker (для этого упражнения), собственный CI-сервер. GitHub Actions уже есть у любого репозитория.

Локально вы ставите только то, что нужно, чтобы **повторить те же проверки до push**. Облачный CI всё равно поставит Python и зависимости заново на чистой машине.

## Локальный запуск

В PowerShell из корня проекта:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Сканер (по умолчанию — `127.0.0.1`, не чужой хост):

```powershell
portscan --host 127.0.0.1 --ports 22,80,443,8080
python -m portscan --host 127.0.0.1 --ports 8000-8010 --json
```

Те же проверки, что в CI:

```powershell
ruff check src tests
pytest --cov=portscan --cov-report=term-missing
```

## Как устроен репозиторий

```text
.github/workflows/ci.yml        ← CI: линтер и тесты на push/PR
.github/workflows/release.yml   ← CD: сборка и Release по тегу
src/portscan/                   ← приложение
tests/                          ← pytest
pyproject.toml                  ← зависимости и настройки инструментов
```

Приложение не тянет сторонние runtime-библиотеки: только `socket`. В CI ставятся лишь инструменты проверки (`ruff`, `pytest`).

## Практика: первый цикл CI

Репозиторий уже создан: https://github.com/fnmzic/cicd-sandbox

Локальный коммит готов. Чтобы GitHub Actions запустился, нужен `git push`. На этом компьютере GitHub ещё не авторизован (ни HTTPS-токен, ни SSH-ключ).

1. Войдите в GitHub из терминала одним из способов:

   ```powershell
   winget install --id GitHub.cli
   gh auth login
   ```

   В мастере выберите GitHub.com → HTTPS → Login with a web browser.

2. Отправьте `main` и откройте вкладку **Actions**:

   ```powershell
   git push -u origin main
   ```

3. Сломайте тест: в `tests/test_scanner.py` замените `assert status.is_open is True` на `False`, закоммитьте и запушьте. CI станет красным — это ожидаемо.

4. Верните тест, запушьте снова. CI снова зелёный. Так вы видите, зачем нужна автоматическая проверка.

## Практика: pull request

CI на `push` в `main` полезен, но в команде обычно проверяют **ветку до слияния**.

```powershell
git checkout -b feature/add-timeout-help
# измените подсказку --timeout в src/portscan/cli.py
git add src/portscan/cli.py
git commit -m "Clarify timeout help text"
git push -u origin feature/add-timeout-help
```

На GitHub откройте **Pull request**. Workflow CI запустится на ветке. Сливайте, когда проверки зелёные.

## Практика: релиз (CD)

Когда версия готова:

```powershell
git checkout main
git pull
git tag v0.1.0
git push origin v0.1.0
```

Workflow **Release** соберёт `dist/*.whl` и `dist/*.tar.gz` и создаст GitHub Release с этими файлами. Смотрите вкладки **Actions** и **Releases**.

Если меняете номер версии, держите его одинаковым в `pyproject.toml` и в теге.

## Что смотреть в GitHub Actions

У упавшего job откройте красный шаг — там полный лог `ruff` или `pytest`. Типичные причины:

- тест не проходит на чистой Ubuntu, хотя у вас локально «всё работало»;
- забыли добавить файл в git;
- синтаксическая ошибка, которую не прогнал линтер.

Имеет смысл гонять `ruff` и `pytest` локально **до** push: так вы экономите циклы и быстрее учитесь.

## Следующие шаги (когда базовый цикл освоен)

- Добавить третью версию Python в матрицу `ci.yml` и посмотреть, как CI гоняет несколько job параллельно.
- Включить обязательные проверки ветки: Settings → Branches → require status checks.
- Заменить GitHub Release на публикацию в [TestPyPI](https://test.pypi.org/) — это уже «доставка в реестр пакетов».
- Собрать Docker-образ в отдельном workflow и публиковать его в GitHub Container Registry.
