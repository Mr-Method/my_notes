---
title: "Usage"
weight: 2
---

# Usage

Усі команди — з каталогу `ndp.pp.ua`. Python 3.12, як у CI.

## Перший запуск

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m mkdocs serve
```

Preview: [http://127.0.0.1:8000](http://127.0.0.1:8000). `serve` дивиться `docs/` і `mkdocs.yml`, перезбирає після збереження.

На Linux/macOS замість `.venv/Scripts/python` — `.venv/bin/python`.

## Збірка без сервера

```bash
.venv/Scripts/python -m mkdocs build
```

Готовий HTML лягає в `site/`. Для перевірки бітих посилань:

```bash
.venv/Scripts/python -m mkdocs build --strict
```

У цьому репо `--strict` зараз сиплеться на відомі биті лінки (`debian13/nodeny.md` → `freeradius_snmp.md`). У `mkdocs.yml` validation навмисно збитий до `info`.

## Як правити сторінку

1. Відкрий `.md` у `docs/`.
2. Зверху front-matter, далі Markdown. Деталі — [Syntax](syntax.md).
3. Збережи. Якщо крутиться `mkdocs serve`, браузер сам перезавантажиться.

Нова сторінка = новий файл. Нова секція = нова папка. Окремий `nav:` писати не треба.

Порядок у меню — `weight`, див. [Plugins](plugins.md).

Картинки клади поруч або в `docs/media/`, лінкуй відносним шляхом: `../media/stop_war.svg`.

## Деплой

Пуш у `main` запускає `.github/workflows/ci.yml`:

1. `pip install -r requirements.txt`
2. `mkdocs gh-deploy --force` → гілка `gh-pages`
3. у корінь `gh-pages` пишеться `CNAME` = `ndp.pp.ua`

Руками те саме:

```bash
.venv/Scripts/python -m mkdocs gh-deploy --force
```

Після першого успішного Action: GitHub → Settings → Pages → гілка `gh-pages`, каталог `/ (root)`.

## sync_docs.py

Скрипт копіює `../git_wiki` → `docs/`: `Home.md` стає `index.md`, кореневі `start.md` і `sidebar.md` пропускаються, якщо на початку файлу немає `---`, скрипт сам додає `title` з першого `#`.

!!! danger "Увага!"

    Не запускай `sync_docs.py`, поки джерелом правди є `docs/`. Скрипт робить `rmtree(docs)` і відновлює лише те, що лежить у `git_wiki`.
