# [ndp.pp.ua](http://ndp.pp.ua)

Сайт нотаток на [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/). Публікується на GitHub Pages, домен `https://ndp.pp.ua/`.

Джерело тексту — `../git_wiki`. Каталог `../data` (DokuWiki) цей проєкт не чіпає.

## Локально

```bash
python -m venv .venv
source .venv/Scripts/activate # Windows bash
source .venv/bin/activate # Linux bash
pip install -r requirements.txt
mkdocs serve
```

Сайт: `http://127.0.0.1:8000`.

`mkdocs serve` показує поточне дерево `docs/` без версій. Уже задеплоєні версії з гілки `gh-pages`:

```bash
mike serve
```

## Версії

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
