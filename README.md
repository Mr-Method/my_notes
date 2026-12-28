# [ndp.pp.ua](http://ndp.pp.ua)

Сайт нотаток на [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/). Публікується на GitHub Pages, домен `https://ndp.pp.ua/`.

Джерело тексту — `../git_wiki`. Каталог `../data` (DokuWiki) цей проєкт не чіпає.

## Локально

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
python sync_docs.py
.venv/Scripts/python -m mkdocs serve
```

Сайт: `http://127.0.0.1:8000`.

`sync_docs.py` зносить `docs/` і збирає його заново з `../git_wiki`: `Home.md` стає `index.md`, кореневі `start.md` і `sidebar.md` не копіюються. Ручні правки в `docs/` після цього зникають. Правити нотатки треба в `git_wiki`, потім знову `sync_docs.py`.

`mkdocs serve` показує поточне дерево `docs/` без версій. Уже задеплоєні версії з гілки `gh-pages`:

```bash
mike serve
```

## Версії

Живі нотатки їдуть однією версією `1.0`. Alias `latest` завжди дивиться на неї, корінь сайту редіректить на `latest`.

```bash
mike deploy --push --update-aliases 1.0 latest
mike set-default --push latest
```

`alias_type: copy`, бо GitHub Pages не віддає symlink: інакше `latest` буде порожній каталог.

Новий зріз, який треба лишити назавжди:

```bash
mike deploy --push --update-aliases 1.1 latest
```

Стара `1.0` на `gh-pages` при цьому не перезбирається.

## GitHub Pages

Пуш у `main` запускає `.github/workflows/ci.yml`: `mkdocs gh-deploy --force`, потім файл `CNAME` у корені `gh-pages`.

Після першого успішного Action: Settings → Pages → гілка `gh-pages`, каталог `/ (root)`.

Адреса: `https://ndp.pp.ua/`
