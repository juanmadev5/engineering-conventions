---
tags: [web, i18n]
---

# Internationalization

Applies to **every** web project regardless of framework. Each web stack's own note names its library.

- **Every app is internationalized, even when it ships in a single language** — not a per-project question.
- **Which languages** a new app (or a significant new app within one) supports is still a question for the developer — never assume it.
- Translation keys live in per-locale JSON files (`i18n/locales/<language>.json`), lazy-loaded per feature where the app is large enough for that to matter.
- **No text shown to a person is written in code**: templates, validation and error messages, the tab title, and the labels of codes the API sends all go through a translation key. Dates and currency names are formatted for the language on screen. Proper names that aren't translated (font families, time-zone identifiers) are data.
- A test fails when the locale files don't have the same keys.
