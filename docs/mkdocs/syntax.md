---
title: "Syntax"
weight: 3
---

# Syntax

Нижче лише те, що увімкнено в цьому `mkdocs.yml`. Вкладки Material (`pymdownx.tabbed`), footnotes, emoji і task lists зараз не підключені — такий синтаксис на сайті не відрендериться.

## Front-matter

YAML між `---`. MkDocs читає стандартні ключі (`title`, `description`). `mkdocs-nav-weight` додає свої, див. [Plugins](plugins.md).

```yaml
---
title: "FreeRADIUS SNMP"
description: "control-socket + snmpd extend"
tags: [debian, freeradius, snmp]
weight: 40
---
```

`title` іде в меню і в `<title>`. Без нього MkDocs візьме перший `#` заголовок. `tags` показуються чіпами на сторінці і збираються на [Tags](../tags.md). Плагін — [Plugins](plugins.md).

Заголовки `#` / `##` самі отримують id. `toc` стоїть з `permalink: true`, `hooks.py` транслітерує кирилицю, тож `## Репозиторій` дає `#repozytorij`, біля заголовка з’являється `¶`. Кастомний id — через `attr_list`: `## Репозиторій {#repo}`.

## Заголовки, списки, лінки

```markdown
# H1
## H2
### H3

- пункт
- ще пункт

1. перший
2. другий

[Usage](usage.md)
[Material](https://squidfunk.github.io/mkdocs-material/)
```

Внутрішній лінк — відносний шлях до `.md`. Після збірки MkDocs перепише його на URL сторінки.

## Admonition

Розширення `admonition` увімкнене. Тип після `!!!`, опційний заголовок у лапках. Тіло — з відступом 4 пробіли.

```markdown
!!! danger "Увага!"

    Пакети з bookworm на trixie не ставляться: `libperl5.36` і `libpcre3`.
```

Робочі типи Material: `note`, `abstract`, `info`, `tip`, `success`, `question`, `warning`, `failure`, `danger`, `bug`, `example`, `quote`. Невідомий тип падає в `note`.

На цьому сайті для попереджень використовується саме `!!! danger "Увага!"`.

Згорнутий блок — `???` замість `!!!`. Це дає `pymdownx.details`. `???+` відкритий за замовчуванням.

```markdown
??? warning "Деталі"

    Текст, який не треба бачити одразу.
```

## Код

Огорожа з мовою. `content.code.copy` малює кнопку копіювання. `pymdownx.superfences` дозволяє вкладені огорожі. Підсвітка — `pymdownx.highlight`.

````markdown
```bash
systemctl restart freeradius
radmin -f /var/run/freeradius/freeradius.sock -e "show version"
```
````

Підсвітка рядків:

````markdown
```yaml hl_lines="2 3"
plugins:
  - search
  - mkdocs-nav-weight
```
````

Інлайн: `freeradius -XC`. Через `pymdownx.inlinehilite` можна вказати мову: `` `#!yaml plugins:` ``.

Анотації коду Material (`# (1)` + список під блоком) потребують `content.code.annotate` — цієї фічі в темі немає.

## Таблиці

Розширення `tables`:

```markdown
| Ключ | Дефолт | Навіщо |
| --- | --- | --- |
| `weight` | `0` | порядок у папці |
| `headless` | `false` | сховати з меню |
```

## Атрибути

`attr_list` вішає класи/id на попередній елемент:

```markdown
Дивись [plugins](plugins.md){ .md-button }
```

## Що не вмикати в тексті, поки немає розширення

| Хочеш | Треба в `markdown_extensions` |
| --- | --- |
| вкладки `=== "Tab"` | `pymdownx.tabbed` |
| `==mark==` | `pymdownx.mark` |
| `- [x] task` | `pymdownx.tasklist` |
| `[^1]` footnotes | `footnotes` |
| `:emoji:` | `pymdownx.emoji` |
