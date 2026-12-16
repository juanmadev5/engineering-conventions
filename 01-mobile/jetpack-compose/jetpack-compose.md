---
tags: [mobile, android, jetpack-compose, kotlin]
---

# Android Jetpack Compose

Android-native UI toolkit — see [tech-stack-map](../../00-global/tech-stack-map.md) for when this is chosen over cross-platform mobile. Builds on `00-global/`.

## Architecture: UI / Domain / Data (MVVM)

Default architecture for every Jetpack Compose project, per [Android's official app architecture guide](https://developer.android.com/topic/architecture). Dependencies always point downward ([architecture-principles](../../00-global/architecture-principles.md)):

```text
UI (Composable + ViewModel) → Domain (UseCase, optional) → Data (Repository + DataSource)
```

- **UI layer** — Composable + `ViewModel`. Composables are pure functions of state: no business logic, no direct data access; render UI state and forward user events upward. One `ViewModel` per screen (or cohesive feature) owns UI state as a single immutable `StateFlow`/`State` (never multiple loosely-related mutable fields) and must be unit-testable without Compose.
- **Domain layer** *(optional)* — `UseCase`/Interactor classes. Add one only when logic is genuinely complex, reused across multiple ViewModels, or combines multiple repositories; otherwise a ViewModel calls a Repository directly.
- **Data layer** — `Repository` + `DataSource`. A Repository is the single source of truth for one data type (centralizes mutations, resolves conflicts, abstracts sources). A DataSource wraps exactly one external source (Retrofit endpoint, Room DAO, DataStore) with no business logic. UI and Domain depend on Repositories' interfaces only, never on a DataSource or Android/Compose framework classes.
- **Unidirectional Data Flow (UDF)**: state flows down (`Repository → ViewModel → Composable`), events flow up (`Composable → ViewModel → Repository`).
- **Single Source of Truth (SSOT)**: every data type has exactly one owner allowed to mutate it — a Repository (or its database for offline-first data) for app data, a ViewModel for pure UI state.

```kotlin
// Data layer — DataSource: wraps one external source, no business logic
class UserRemoteDataSource(private val api: UserApi) {
    suspend fun fetchUser(id: String): UserDto = api.getUser(id)
}

// Data layer — Repository: single source of truth, exposed as an interface
interface UserRepository {
    val currentUser: Flow<User?>
    suspend fun refresh(id: String)
}

class UserRepositoryImpl(
    private val remote: UserRemoteDataSource,
) : UserRepository {
    private val _currentUser = MutableStateFlow<User?>(null)
    override val currentUser: Flow<User?> = _currentUser.asStateFlow()

    override suspend fun refresh(id: String) {
        val dto = remote.fetchUser(id)
        _currentUser.value = User(name = dto.name, email = dto.email)
    }
}

// UI layer — ViewModel: transforms repository data into UI state
class UserProfileViewModel(
    private val repository: UserRepository,
) : ViewModel() {
    val uiState: StateFlow<User?> = repository.currentUser
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)

    fun onRefresh(id: String) = viewModelScope.launch { repository.refresh(id) }
}
```

## Project structure

Packaged per feature. Only create folders (including a feature's `domain/`) once they have a file:

```text
app/
  core/                 # shared utilities, DI modules, constants, error types
  feature/<feature>/
    domain/             # use cases, repository interfaces, models — pure Kotlin
    data/               # repository implementations, DTOs, remote/local data sources
    presentation/       # Composables (View), ViewModels, UI state
```

## Conventions & coding standards

- **Naming**: files/classes `PascalCase.kt`, functions/properties `camelCase`, Composable functions `PascalCase`.
- **Constants**: `companion object` `const val` (except UI strings and dimensions — see below).
- **Callback/lambda parameters** (`.map`/`.filter`/`.fold` chains): `it` counts as a generic placeholder when it obscures meaning — name it explicitly:

```kotlin
// Bad
val errorsByField = validationErrors
    .fold(mutableMapOf<String, MutableList<String>>()) { acc, e ->
        acc.getOrPut(e.field) { mutableListOf() }.add(e.message)
        acc
    }

// Good
val errorsByField = validationErrors
    .fold(mutableMapOf<String, MutableList<String>>()) { accumulated, validationError ->
        accumulated.getOrPut(validationError.field) { mutableListOf() }.add(validationError.message)
        accumulated
    }
```

- **Enums**: Kotlin `enum class` for closed sets; serialize with `.name` (never `.ordinal`).
- **Doc-comments**: KDoc `/** */` when [engineering-principles](../../00-global/engineering-principles.md)'s Comments rule qualifies (e.g. multi-step `.map().fold()` pipelines, complex generics, Strategy/Visitor implementations).

## Styling

- Material 3 theming (`MaterialTheme`, design tokens as constants) — never hardcoded colors in Composables.

## No hardcoded strings or dimensions

Strict rule, no exceptions — stricter than Kotlin `const val` for these two categories:

- **All user-facing strings** go in `res/values/strings.xml`, referenced via `stringResource(R.string.xxx)` — never a string literal inside `Text()`, `contentDescription`, etc. Still confirm upfront with the developer whether multi-language support is needed, since that affects key organization and `plurals` from the start.
- **All dimensions** (padding, spacing, sizes, corner radii, elevations) go in `res/values/dimens.xml`, referenced via `dimensionResource(R.dimen.xxx)` — never an inline `.dp`/`.sp` literal in a Composable.

## Dependency injection

- **Hilt** for all DI (per-feature modules where it makes sense, app-level singletons in `core/di`).

## Navigation

- **Navigation 3** (Compose-first navigation, successor to Navigation Compose) — the app owns the back stack directly as a mutable list of routes.

## Async / reactive

- Kotlin **Coroutines + Flow** (`StateFlow` for ViewModel UI state, `Flow` for repository streams). No RxJava/RxJS unless interoperating with legacy Rx code.

## Responsiveness

Builds on [responsive-design](../../00-global/responsive-design.md):

- Use Material 3's `WindowSizeClass` (adaptive layouts) and `BoxWithConstraints` across phone/tablet/foldable sizes — never a fixed `dp` layout assuming one screen size.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- `./gradlew lint` — Android Lint (resource misuse, manifest issues, API-level/performance warnings).
- `./gradlew detekt` — Kotlin static analysis (complexity, style, bug patterns). Both must pass clean.
