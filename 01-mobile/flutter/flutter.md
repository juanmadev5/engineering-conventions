---
tags: [mobile, flutter, dart]
---

# Flutter

Cross-platform mobile (iOS and Android from one codebase). Builds on `00-global/`.

## Architecture: UI / Domain / Data (MVVM)

Default architecture for every Flutter project, per [Flutter's official app-architecture guide](https://docs.flutter.dev/app-architecture/case-study). Dependencies always point downward ([architecture-principles](../../00-global/architecture-principles.md)):

```text
View → ViewModel → (Use-Case →) Repository → Service
```

- **UI layer** — `View` + `ViewModel` (1:1). Views are dumb widgets: only layout, animation, and simple conditionals — no business logic, no direct data access. ViewModels expose UI state (streams/values) and **Commands** (callback methods for user interactions) and must be unit-testable without pumping a widget tree.
- **Domain layer** *(optional)* — `Use-Case`s. Add one only when two or more ViewModels use the same logic, or when the logic combines two or more repositories. In every other case the ViewModel calls the Repository directly.
- **Data layer** — `Repository` + `Service`. A Repository is the single source of truth for one data type (transforms raw models into domain models, owns caching/retry/refresh). A Service is a stateless wrapper around exactly one external data source (REST endpoint, platform channel, local storage). UI and Domain depend on Repositories' abstract interfaces only, never on a Service or Flutter widgets.
- **Cardinality**: `View↔ViewModel` 1:1; `ViewModel→Repository/Use-Case` many:1; `Repository↔Service` many:many; `Repository→Repository` never happens (combine repositories in a ViewModel or Use-Case).

```dart
// Data layer — Service: stateless wrapper, one external source, no business logic
class UserApiService {
  UserApiService(this._httpClient);
  final Dio _httpClient;

  Future<UserApiModel> fetchUser(String id) async { /* ... */ }
}

// Data layer — Repository: source of truth, exposed as an abstract interface
abstract class UserRepository {
  Stream<User?> get currentUser;
  Future<void> refresh(String id);
}

class UserRepositoryRemote implements UserRepository {
  UserRepositoryRemote(this._service);
  final UserApiService _service;
  final _controller = StreamController<User?>.broadcast();

  @override
  Stream<User?> get currentUser => _controller.stream;

  @override
  Future<void> refresh(String id) async {
    final apiModel = await _service.fetchUser(id);
    _controller.add(User(name: apiModel.name, email: apiModel.email));
  }
}

// UI layer — ViewModel: transforms repository data into UI state, exposes Commands
class UserProfileViewModel {
  UserProfileViewModel(this._repository);
  final UserRepository _repository;

  Stream<User?> get user => _repository.currentUser;
  Future<void> refreshCommand(String id) => _repository.refresh(id);
}
```

## Project structure (hybrid)

UI is organized **by feature** (vertical slice); Domain and Data are organized **by type** (layered). This is the complete tree, read per [folder discipline](../../00-global/architecture-principles.md#folder-discipline):

```text
lib/
  main.dart
  ui/
    core/
      theme/
        app_theme.dart
      widgets/
        primary_button.dart
    orders/
      view_models/
        orders_cubit.dart
        orders_state.dart
      widgets/
        orders_screen.dart
        order_card.dart
  domain/
    models/
      order.dart
      order_status.dart
      order_exceptions.dart
    use_cases/
      cancel_order_use_case.dart
  data/
    repositories/
      order_repository.dart
      order_repository_remote.dart
    services/
      api_client.dart
      orders_api_service.dart
    models/
      order_api_model.dart
  config/
    dependencies.dart
    orders_module.dart
  routing/
    app_router.dart
    route_paths.dart
  utils/
    app_logger.dart
  l10n/
    app_en.arb
test/
  ui/orders/view_models/orders_cubit_test.dart
  data/repositories/order_repository_remote_test.dart
```

| Folder | Files that go in it | Name pattern → example | What never goes in it |
| --- | --- | --- | --- |
| `ui/<feature>/view_models/` | The Cubit of each screen. | `<screen>_cubit.dart` → `orders_cubit.dart` | Widgets, `BuildContext`, calls to a service. |
| `ui/<feature>/view_models/` | Its sealed states. | `<screen>_state.dart` → `orders_state.dart` | Logic. |
| `ui/<feature>/widgets/` | The View: one screen widget per route. | `<screen>_screen.dart` → `orders_screen.dart` | Business rules, repositories, services. |
| `ui/<feature>/widgets/` | Pieces of the screen only this feature uses. | `<entity>_<piece>.dart` → `order_card.dart` | Business rules, repositories, services. |
| `ui/core/theme/` | `ThemeData` and design tokens. | `app_theme.dart` | Widgets. |
| `ui/core/widgets/` | Widgets two or more features use. | `<name>.dart` → `primary_button.dart` | Anything that knows one feature. |
| `domain/models/` | Immutable entities and enums the app works with. | `<entity>.dart`, `<entity>_<concept>.dart` → `order.dart`, `order_status.dart` | JSON parsing, Flutter imports. |
| `domain/models/` | Typed domain exceptions. | `<entity>_exceptions.dart` → `order_exceptions.dart` | HTTP or platform exceptions. |
| `domain/use_cases/` | One class per use case, only when the rule in [Architecture](#architecture-ui--domain--data-mvvm) calls for it. | `<verb>_<entity>_use_case.dart` → `cancel_order_use_case.dart` | Calls to a service, Flutter imports. |
| `data/repositories/` | The abstract repository of one data type. | `<entity>_repository.dart` → `order_repository.dart` | Raw API models in its methods. |
| `data/repositories/` | Its implementation: caching, retries, and conversion from API model to domain model. | `<entity>_repository_<source>.dart` → `order_repository_remote.dart` | Another repository, widgets. |
| `data/services/` | The shared `dio` client and one stateless class per external source. | `api_client.dart`, `<feature>_api_service.dart` → `orders_api_service.dart` | State, business rules, domain models. |
| `data/models/` | Raw API models with `fromJson`/`toJson`. | `<entity>_api_model.dart` → `order_api_model.dart` | Business rules. |
| `config/` | GetIt registration: one module per feature and the file that calls them all. | `<feature>_module.dart`, `dependencies.dart` → `orders_module.dart` | Logic. |
| `routing/` | The go_router setup, its redirects, and the route path constants. | `app_router.dart`, `route_paths.dart` | Widgets. |
| `utils/` | Stateless helpers that know no feature, and the logger setup. | `<name>.dart` → `app_logger.dart` | Business rules, API calls. |
| `l10n/` | ARB files, one per language, when the app has [several languages](#internationalization-i18n). | `app_<language>.arb` → `app_en.arb` | Code. |
| `test/` | Tests, mirroring the path of the file they cover under `lib/`. | `<file>_test.dart` → `orders_cubit_test.dart` | Production code. |

## Conventions & coding standards

- **Naming**: files `snake_case.dart`, classes `PascalCase`, members/variables `camelCase`, constants `camelCase`.
- **Callback/lambda parameters** (`.map`/`.where`/`.fold` chains):

```dart
// Bad
final errorsByField = validationErrors
    .fold<Map<String, List<String>>>({}, (acc, e) {
  acc.putIfAbsent(e.field, () => []).add(e.message);
  return acc;
});

// Good
final errorsByField = validationErrors
    .fold<Map<String, List<String>>>({}, (accumulated, validationError) {
  accumulated.putIfAbsent(validationError.field, () => []).add(validationError.message);
  return accumulated;
});
```

- **Widgets**: small, composable widgets, never large `build()` methods; extract when a subtree has its own responsibility or is reused.
- **Null-safety**: mandatory; avoid `!` (force-unwrap) except where non-nullability is exhaustively proven in the same scope.
- **Enums**: use Dart `enum` for closed sets and serialize with `.name` (never `.index`).
- **Doc-comments**: `///` when [engineering-principles](../../00-global/engineering-principles.md)'s Comments rule qualifies (e.g. multi-step `.map().fold()` pipelines, complex generics, Strategy/Visitor widgets).

## Styling

- Centralized theme (`ThemeData`, design tokens as constants) — never hardcoded colors/spacing scattered across widgets.

## State management

- **Cubit** (`flutter_bloc`), always — never a full `Bloc` with events.
- The Cubit is the screen's ViewModel, in `ui/<feature_name>/view_models/`. Model states as sealed classes/unions, never raw strings/bools/enum indices.

## Dependency injection

- **GetIt** as service locator, registered at startup via per-feature registration modules in `config/` (keep `main.dart` clean).

## HTTP

- **`dio`**, always — one client in `data/services/api_client.dart` with its interceptors, never the `http` package.

## Navigation

- **go_router** for all routing, including deep links and nested navigation.

## Internationalization (i18n)

- **Always ask upfront** on a new Flutter app (or significant sub-app) whether it needs multiple languages — never assume either way.
- **If yes**: `flutter_localizations` + `intl` with ARB files (`lib/l10n/*.arb`) and `flutter gen-l10n`. Route all user-facing strings through it from day one, even for a single-language initial release.
- **If no**: plain UI strings are fine, kept out of widget bodies in a single constants file (`ui/core/strings.dart`) per DRY.

## Responsiveness

Builds on [responsive-design](../../00-global/responsive-design.md):

- Use `LayoutBuilder` / `MediaQuery` (or a breakpoints abstraction built on them) to adapt across phone/tablet form factors and orientations — never hardcode fixed device dimensions.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- `flutter analyze` — must pass clean with no new errors, warnings, or lints.
