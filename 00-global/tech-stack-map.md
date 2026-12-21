---
tags: [global, index, tech-stack]
---

# Tech Stack Map

Decision map: given a project's shape, which technology to reach for. Read once at project-definition time to pick (or confirm) the stack.

## Frontend / client

| Project shape | Choice | Notes |
| --- | --- | --- |
| Mobile app | [flutter](../01-mobile/flutter/flutter.md) (cross-platform) or [jetpack-compose](../01-mobile/jetpack-compose/jetpack-compose.md) (Android-native) | Compose when Android-only and needing deep platform integration; Flutter otherwise. |
| Complex web app, heavy business logic | [angular](../02-web/angular/angular.md) | Structured, opinionated, scales with team size and complexity. |
| Medium/small web app, or a simple landing page | [vuejs](../02-web/vuejs/vuejs.md) or [react](../02-web/react/react.md) | Equivalent defaults — pick per the team/project's preference; neither is a "smaller" choice. Less ceremony than Angular. |
| Every web project (shared) | [architecture](../02-web/architecture.md), [web-conventions](../02-web/web-conventions.md), [tailwind-css](../02-web/tailwind-css.md), [internationalization](../02-web/internationalization.md) | Feature-first, `pnpm`, Tailwind CSS, and i18n always — no exceptions. |

## Backend

| Project shape | Choice | Notes |
| --- | --- | --- |
| Every project that needs a backend | [aspnet-core](../03-backend/aspnet-core/aspnet-core.md) or [spring-boot](../03-backend/spring-boot/spring-boot.md) | Equivalent defaults — pick per the team/project's language ecosystem (.NET vs Java); neither is a "smaller" choice. Default even for small APIs. |
| Every backend project (shared) | [architecture](../03-backend/architecture.md), [backend-conventions](../03-backend/backend-conventions.md), and (for REST APIs) [rest-api-design](../03-backend/rest-api-design.md) | Feature-first layout (vertical slices or layers per feature, fixed by the stack) with feature controllers, SQL migrations, Redis caching, and REST contract. |

## Composing a project's conventions

Once the stack is picked from the tables above, follow the reading order and convention-generation workflow in the root [README](../README.md#how-an-agent-should-use-this-repository).
