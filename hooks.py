"""Latin heading ids: Ukrainian/Russian titles transliterate instead of keeping Cyrillic."""

from __future__ import annotations

import re

TR = str.maketrans(
    {
        "а": "a",
        "б": "b",
        "в": "v",
        "г": "h",
        "ґ": "g",
        "д": "d",
        "е": "e",
        "є": "je",
        "ж": "zh",
        "з": "z",
        "и": "y",
        "і": "i",
        "ї": "ji",
        "й": "j",
        "к": "k",
        "л": "l",
        "м": "m",
        "н": "n",
        "о": "o",
        "п": "p",
        "р": "r",
        "с": "s",
        "т": "t",
        "у": "u",
        "ф": "f",
        "х": "kh",
        "ц": "ts",
        "ч": "ch",
        "ш": "sh",
        "щ": "shch",
        "ь": "",
        "ю": "ju",
        "я": "ja",
        "ё": "e",
        "ъ": "",
        "ы": "y",
        "э": "e",
        "А": "a",
        "Б": "b",
        "В": "v",
        "Г": "h",
        "Ґ": "g",
        "Д": "d",
        "Е": "e",
        "Є": "je",
        "Ж": "zh",
        "З": "z",
        "И": "y",
        "І": "i",
        "Ї": "ji",
        "Й": "j",
        "К": "k",
        "Л": "l",
        "М": "m",
        "Н": "n",
        "О": "o",
        "П": "p",
        "Р": "r",
        "С": "s",
        "Т": "t",
        "У": "u",
        "Ф": "f",
        "Х": "kh",
        "Ц": "ts",
        "Ч": "ch",
        "Ш": "sh",
        "Щ": "shch",
        "Ь": "",
        "Ю": "ju",
        "Я": "ja",
        "Ё": "e",
        "Ъ": "",
        "Ы": "y",
        "Э": "e",
    }
)


def slugify_latin(value: str, separator: str) -> str:
    """toc slugify(value, separator) with Cyrillic transliteration."""
    value = value.strip().lower().translate(TR)
    value = re.sub(r"[^\w\s-]", "", value, flags=re.ASCII)
    value = re.sub(r"[-\s]+", separator, value)
    return value.strip(separator)


def on_config(config, **kwargs):
    mdx = config.setdefault("mdx_configs", {})
    toc = mdx.setdefault("toc", {})
    toc["slugify"] = slugify_latin
    toc["permalink"] = True
    return config
