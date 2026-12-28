---
title: "Plugins"
weight: 4
---

# Plugins

У `mkdocs.yml` зараз три плагіни:

```yaml
plugins:
  - search
  - mkdocs-nav-weight
  - tags
```

## search

Вбудований пошук MkDocs. Індекс збирається разом із сайтом, окремий сервер не потрібен. Material малює поле пошуку, `search.suggest` і `search.highlight`.

Мова стемінгу за замовчуванням береться з `theme.language: uk`.

## mkdocs-nav-weight

Порядок меню задається ключами у front-matter, без `nav:` і без `.pages`. Менше `weight` — вище в **тій самій папці**. Однакові ваги лишають попередній порядок (стабільне сортування).

### Ключі сторінки

| Ключ | Тип | Дефолт | Що робить |
| --- | --- | --- | --- |
| `weight` | number | `0` | порядок сторінки в папці |
| `headless` | bool | `false` | сховати з меню; URL лишається живим |
| `retitled` | bool | `false` | лише `index.md`: назва секції = `title` цього файлу |
| `empty` | bool | `false` | лише `index.md`: файл не показувати, лишити як метадані секції |

Приклад:

```yaml
---
title: "Debian configure"
weight: 1
---
```

### Секції і `index.md`

`weight` у `index.md` задає порядок **папки** серед сусідів, не порядок самої index-сторінки. Сама `index.md` у меню папки завжди перша: плагін дає їй `index_weight: -10`.

Якщо в папці немає `index.md`, вага секції = `0`. Тоді `weight` на звичайних сторінках рухає лише пункти всередині папки, а самі папки між собою не переставляються.

Щоб поставити `debian130` вище за `perl`:

```yaml
---
title: "Debian 13.0"
weight: 10
retitled: true
---

# Debian 13.0
```

Цей файл має лежати як `docs/debian130/index.md`.

Секція `mkdocs` уже так зроблена: `docs/mkdocs/index.md` має `weight: 100` і `retitled: true`, тому в меню вона внизу і називається `MkDocs`.

### Опції плагіна

Дефолти, які зараз діють (у `mkdocs.yml` плагін підключений без override):

| Параметр | Дефолт | Зміст |
| --- | --- | --- |
| `section_renamed` | `false` | `true` = усі секції беруть назву з `title` свого `index.md` |
| `index_weight` | `-10` | вага самої index-сторінки всередині папки |
| `default_page_weight` | `0` | вага сторінки без `weight` |
| `reverse` | `false` | `true` = більший `weight` вище |
| `headless_included` | `false` | чи класти headless-сторінки в `nav.pages` |
| `warning` | `true` | варнінг на кривий тип у front-matter |

Явно:

```yaml
plugins:
  - search
  - mkdocs-nav-weight:
      default_page_weight: 1000
      section_renamed: true
```

`default_page_weight: 1000` корисно, якщо без `weight` сторінки мають падати в кінець папки.

Сховати чернетку:

```yaml
---
title: "Draft"
headless: true
---
```

## tags

Вбудований плагін Material, окремий pip-пакет не потрібен. Читає `tags` зі front-matter, малює чіпи під заголовком сторінки.

```yaml
---
title: "Debian configure"
tags: [debian, configure, install]
---
```

Індекс — `docs/tags.md`. Маркер замінюється списком тегів і сторінок:

```markdown
# Tags

<!-- material/tags -->
```

Клік по чіпу веде на цей індекс, уже відфільтрований по тегу. `tags_file` у Material 9.6+ deprecated.

## Markdown extensions

Це не плагіни MkDocs, але саме вони дають синтаксис зі сторінки [Syntax](syntax.md):

```yaml
markdown_extensions:
  - admonition
  - attr_list
  - tables
  - toc:
      permalink: true
  - pymdownx.details
  - pymdownx.highlight:
      anchor_linenums: true
  - pymdownx.inlinehilite
  - pymdownx.superfences
```

`toc.permalink` малює `¶`. `anchor_linenums` дає якорі на номери рядків у підсвіченому коді.
