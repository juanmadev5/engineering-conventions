---
tags: [web, architecture]
---

# Web Architecture

Used on **every** web project regardless of framework — [angular](angular/angular.md), [vuejs](vuejs/vuejs.md), [react](react/react.md). Each stack's own notes add its folder layout and code examples.

- **Every web app is organized by feature** (Vertical Slice in spirit): each feature owns everything it needs and features are largely independent. The size of the app and the framework don't change it, and it is not a per-project or per-change choice.
- The folders mean the same in every stack; only the name of the one that holds a feature's logic follows the framework's own idiom.
- Complexity is added inside a feature only when the current structure visibly causes friction (duplicated logic, tangled dependencies, hard-to-test business rules) — not preemptively, and never by switching to a layered architecture.
