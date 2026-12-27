---
tags: [web, architecture]
---

# Web Architecture

Applies to **every** web project regardless of framework, building on [architecture-principles](../00-global/architecture-principles.md). Each web stack's own note only adds its root path, framework-specific folder/file naming, and stack-specific steps.

## Feature-first

- **Every web app is organized by feature** (Vertical Slice in spirit): each feature owns everything it needs and features are largely independent. App size and framework don't change this, and it is not a per-project or per-change choice.
- The folders mean the same in every web stack; only the folder that holds a feature's logic follows the framework's idiom (`<logic>/`, named in the stack note).
- Complexity is added inside a feature only when the current structure visibly causes friction (duplicated logic, tangled dependencies, hard-to-test business rules) — never preemptively, and never by switching to a layered architecture.
- A project with several web apps uses the same folder names in all of them.
- Business logic lives in the feature's logic layer (`<logic>/`), never inline in views/components. A view takes what it needs from its logic unit; child components only take inputs/props and emit outputs/events.

## Folder layout

```text
<src>/
  features/
    <feature>/          # kebab-case, plural when it names a collection
      views/  components/  <logic>/  services/
      types/  stores/  constants/  utils/
  shared/               # what no feature owns, plus app-wide pieces
    api/                # shared HTTP client / interceptors and error normalization
    components/         # base inputs, buttons, dialogs and the like
    config/             # the only code that reads environment settings
    <shared-extras>/    # shared logic/directives/pipes per stack
    constants/          # route and storage-key constants
    errors/             # global error boundary/handler and fatal error state
    forms/              # shared form helpers, reusable validators and their messages
    logging/            # loglevel setup
    testing/            # test helpers
    types/  utils/
  i18n/                 # setup and locales/<language>.json
  layout/  router/
```

What each folder of a feature holds:

| Folder | What goes in it | What never goes in it |
| --- | --- | --- |
| `views/` | One component per routed screen: it takes data and actions from `<logic>/` and arranges components. | Business rules, API calls, components without a route. |
| `components/` | Pieces of a screen only this feature uses: they receive inputs/props and emit outputs/events. | API calls, access to a store or to the router, business rules. |
| `<logic>/` | The feature's logic: loading and saving through the API abstraction, state of the screen, decisions, forms and their schemas. | UI markup, direct use of the HTTP client. |
| `services/` | The HTTP implementation of the feature's API abstraction, through the shared HTTP client. | Decisions, screen state, user-facing texts. |
| `types/` | The API abstraction, request/response shapes, view models and enums. | Functions with logic, fixed values. |
| `stores/` | State that must survive leaving the screen. | State only one screen uses, API calls. |
| `constants/` | Fixed values and lookup tables, such as status → translation key. | Values that depend on the environment, user-facing texts. |
| `utils/` | Pure functions that transform or format data. | State, framework imports, API calls, business decisions. |

Each stack's note lists the exact files of each folder, with their name patterns and an example.

## Where each thing goes

Go down the list and stop at the **first** question answered with yes. It decides the folder under `<src>/`.

| # | Question about the new code | Folder |
| --- | --- | --- |
| 1 | Is it text the user reads? | `i18n/locales/` |
| 2 | Is it a route or an access guard/rule? | `router/` (route names or paths in `shared/constants/`) |
| 3 | Is it the frame around the screens (menu, header)? | `layout/` |
| 4 | Is it how every request is sent or how its errors are read? | `shared/api/` |
| 5 | Does it read a setting from the environment? | `shared/config/` |
| 6 | Is it the global error handler/boundary or a fatal error state? | `shared/errors/` |
| 7 | Do two or more features use it, and does it belong to no feature's business area? | `shared/`, in the folder that matches what it is |
| 8 | Is it a whole screen with a route? | `features/<feature>/views/` |
| 9 | Is it a piece of a screen (it renders UI markup)? | `features/<feature>/components/` |
| 10 | Is it state that must survive leaving the screen? | `features/<feature>/stores/` |
| 11 | Does it use framework state/reactivity, decide something, or hold a form? | `features/<feature>/<logic>/` |
| 12 | Does it call the API? | `features/<feature>/services/`, with its abstraction in `types/` |
| 13 | Is it only the shape of data? | `features/<feature>/types/` |
| 14 | Is it a value that never changes, or a lookup table? | `features/<feature>/constants/` |
| 15 | Is it a pure function with no state and no framework dependency? | `features/<feature>/utils/` |

If no question gets a yes, ask the developer instead of picking a folder or creating a new one.

Cases that look like two places at once:

- **Something of one feature that another starts using** stays in its feature while it is about that business area, and the other feature imports it from there; it moves to `shared/` when no feature owns it.
- **A business rule inside a component** (a condition, a calculation, a conversion before sending) belongs in the feature's `<logic>/`.
- **A constant used by one file** stays in that file, named.

## Adding something new

### A new operation in an existing feature

1. **Shapes**: request and response in `types/` with the API's field names.
2. **Abstraction**: add the method to the feature's API interface/abstract class in `types/`.
3. **HTTP**: implement it in `services/` through the shared HTTP client. Never call the HTTP client from `<logic>/` or a component.
4. **Logic**: put it in `<logic>/`, receiving/injecting the API abstraction so a test can replace it. The view only draws and forwards events.
5. **Form**: if the user types something, follow [web-conventions](web-conventions.md#forms) and the stack's `## Forms` section.
6. **Texts**: add keys to every locale file, including a label for any new code the API sends.
7. **Tests**, only in the cases [engineering-principles](../00-global/engineering-principles.md#testing) makes mandatory or when the developer asks: test the logic unit (the success case and the rejected one).

### A new feature or screen

1. Create `features/<feature>/` with only the folders it actually needs.
2. Add data shapes, API abstraction, and HTTP implementation as above (plus DI binding where required by the stack).
3. **State**: what only this screen needs stays in its `<logic>/`; what must survive leaving it goes in `stores/`. A store holding session data is cleared when the session ends.
4. **View** in `views/`.
5. **Route**, nested under the layout route that carries its access guard/rule.
6. **Menu** entry, with its text in every locale file.

### A new setting

1. Any value built into the frontend bundle is public — **never a secret**.
2. Register, type, and read it in `shared/config/`, per the stack note.
3. If the app is built into a container image, pass it as a build argument there too.
4. Document it where the project documents its configuration ([readme-conventions](../00-global/readme-conventions.md)).
