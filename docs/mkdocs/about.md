---
title: "About"
weight: 1
---

# About

Сайт нотаток на [MkDocs](https://www.mkdocs.org/) з темою [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/). Живе на GitHub Pages, канонічна адреса `https://ndp.pp.ua/`.

Мова інтерфейсу — `uk`. Пошук, підсвітка коду, копіювання блоків і згортання гілок меню дає тема Material.

## Стек

| Пакет | Навіщо |
| --- | --- |
| `mkdocs` 1.6.x | генератор статики |
| `mkdocs-material` ≥ 9.8.3 | тема, пошук UI, admonition-стилі |
| `mkdocs-nav-weight` ≥ 0.3.0 | порядок меню через `weight` у front-matter |
| `tags` (Material) | мітки з front-matter, індекс на [Tags](../tags.md) |

Конфіг — `mkdocs.yml` у корені `ndp.pp.ua`. Вихід збірки — `site/` (у `.gitignore`).

## Каталоги

| Шлях | Роль |
| --- | --- |
| `docs/` | Markdown, який зараз збирає MkDocs |
| `docs/index.md` | головна |
| `docs/mkdocs/` | ця шпаргалка |
| `docs/tags.md` | індекс тегів (`<!-- material/tags -->`) |
| `../git_wiki/` | історичне джерело для `sync_docs.py` |
| `../data/` | DokuWiki, цей проєкт його не чіпає |
| `.github/workflows/ci.yml` | `mkdocs gh-deploy` після пушу в `main` |

`nav` у `mkdocs.yml` немає: дерево будується з файлової структури `docs/`. Папка = секція, `*.md` = сторінка. Заголовок сторінки береться з `title` у front-matter, інакше з першого `#`.

## Поточний стан джерел

`sync_docs.py` зносить `docs/` і копіює `../git_wiki`. Після такого прогону ручні правки в `docs/` зникають, включно з цим розділом.

Зараз частина нотаток уже правиться прямо в `docs/` (`debian130/`, `mkdocs/`). `git_wiki/debian130` немає. Поки так, `sync_docs.py` не запускай.

!!! danger "Увага!"

    `python sync_docs.py` видаляє весь `docs/` і збирає його заново з `git_wiki`. Сторінки, яких немає в `git_wiki`, пропадуть.
