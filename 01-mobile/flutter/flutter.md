---
tags: [mobile, flutter, dart]
---

# Flutter

Cross-platform mobile. Default choice for mobile projects shipping on both iOS and Android from one codebase — see [tech-stack-map](../../00-global/tech-stack-map.md). Builds on `00-global/`.

## Architecture: UI / Domain / Data (MVVM)

Default architecture for every Flutter project, per [Flutter's official app-architecture guide](https://docs.flutter.dev/app-architecture/case-study). Dependencies always point downward ([architecture-principles](../../00-global/architecture-principles.md)):

```text
View → ViewModel → (Use-Case →) Repository → Service
```

- **UI layer** — `View` + `ViewModel` (1:1). Views are dumb widgets: only layout, animation, and simple conditionals — no business logic, no direct data access. ViewModels expose UI state (streams/values) and **Commands** (callback methods for user interactions) and must be unit-testable without pumping a widget tree.
- **Domain layer** *(optional)* — `Use-Case`s. Add one only when logic is genuinely complex, reused across multiple ViewModels, or combines multiple repositories; otherwise a ViewModel calls a Repository directly.
- **Data layer** — `Repository` + `Service`. A Repository is the single source of truth for one data type (transforms raw models into domain models, owns caching/retry/refresh). A Service is a stateless wrapper around exactly one external data source (REST endpoint, platform channel, local storage). UI and Domain depend on Repositories' abstract interfaces only, never on a Service or Flutter widgets.
- **Cardinality**: `View↔ViewModel` 1:1; `ViewModel→Repository/Use-Case` many:1; `Repository↔Service` many:many; `Repository→Repository` never happens (combine repositories in a ViewModel or Use-Case).

```dart
// Data layer — Service: stateless wrapper, one external source, no business logic
class UserApiService {
  UserApiService(this._httpClient);
  final http.Client _httpClient;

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

UI is organized **by feature** (vertical slice); Domain and Data are organized **by type** (layered). Only create folders (including `domain/use_cases/`) once they have a file:

```text
lib/
  ui/
    core/               # shared widgets, theme
    <feature_name>/
      view_models/      # ViewModel (Bloc/Cubit) per View
      widgets/
  domain/
    models/             # domain entities
    use_cases/          # only when a feature actually needs one
  data/
    repositories/       # single source of truth per data type, no Flutter deps
    services/           # stateless wrappers around one external source (remote/local)
    models/             # raw/API models, distinct from domain models
```

## Conventions & coding standards

- **Naming**: files `snake_case.dart`, classes `PascalCase`, members/variables `camelCase`, constants `camelCase` (or `SCREAMING_SNAKE_CASE` only if the project already uses it consistently).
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

- **Widgets**: prefer small, composable widgets over large `build()` methods; extract when a subtree has its own responsibility or is reused.
- **Null-safety**: mandatory; avoid `!` (force-unwrap) except where non-nullability is exhaustively proven in the same scope.
- **Enums**: use Dart `enum` for closed sets and serialize with `.name` (never `.index`).
- **Doc-comments**: `///` when [engineering-principles](../../00-global/engineering-principles.md)'s Comments rule qualifies (e.g. multi-step `.map().fold()` pipelines, complex generics, Strategy/Visitor widgets).

## Styling

- Centralized theme (`ThemeData`, design tokens as constants) — never hardcoded colors/spacing scattered across widgets.

## State management

- **Bloc** (`flutter_bloc`) for features with genuinely complex state (multiple events, transitions, side effects).
- **Cubit** for simple state — don't reach for full Bloc when a Cubit says the same thing with less ceremony.
- Both act as the feature's ViewModel in `ui/<feature_name>/view_models/`. Model states and events as sealed classes/unions, never raw strings/bools/enum indices.

## Dependency injection

- **GetIt** as service locator, registered at startup via per-feature registration modules (keep `main.dart` clean).

## Navigation

- **go_router** for all routing, including deep links and nested navigation.

## Internationalization (i18n)

- **Always ask upfront** on a new Flutter app (or significant sub-app) whether it needs multiple languages — never assume either way.
- **If yes**: `flutter_localizations` + `intl` with ARB files (`lib/l10n/*.arb`) and `flutter gen-l10n`. Route all user-facing strings through it from day one, even for a single-language initial release.
- **If no**: plain UI strings are fine, kept out of widget bodies in a single constants file (e.g. `strings.dart`) per DRY.

## Responsiveness

Builds on [responsive-design](../../00-global/responsive-design.md):

- Use `LayoutBuilder` / `MediaQuery` (or a breakpoints abstraction built on them) to adapt across phone/tablet form factors and orientations — never hardcode fixed device dimensions.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- `flutter analyze` (or `dart analyze`) — must pass clean with no new errors, warnings, or lints.
