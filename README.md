# Common Sense — A Parallel Edition

Thomas Paine's *Common Sense* (1776), rendered in modern English and displayed side-by-side with the complete original text, aligned paragraph by paragraph. Nothing cut, nothing added, nothing softened.

**Live site:** https://aptera-motors-it.github.io/common-sense-1776/

## Contents

| File | Purpose |
|---|---|
| `index.html` | The finished site (self-contained; only external dependency is Google Fonts) |
| `original.txt` | The 1776 Bradford-edition text, from [Project Gutenberg eBook #147](https://www.gutenberg.org/ebooks/147) |
| `modern.md` | The complete modern-English rendering |
| `build.py` | Parses both texts, aligns them paragraph-by-paragraph, and generates `index.html` from `template.html` |
| `template.html` | Page shell: design, CSS, and JS |
| `parse.py` | Diagnostic script used to verify paragraph alignment |

## Rebuilding

```
python build.py
```

Most paragraphs pair 1:1. The handful of places where the modern rendering splits or merges Paine's paragraphs (his single enormous Samuel passage, quote attributions, translator footnotes) are handled by explicit row specs in `build.py`.

## License

The original text is in the public domain. The modern rendering is released to the public domain as well.
