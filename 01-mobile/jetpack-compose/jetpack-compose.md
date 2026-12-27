---
tags: [mobile, android, jetpack-compose, kotlin]
---

# Android Jetpack Compose

Android-native UI toolkit. Builds on `00-global/`.

## Architecture: UI / Domain / Data (MVVM)

Default architecture for every Jetpack Compose project, per [Android's official app architecture guide](https://developer.android.com/topic/architecture). Dependencies always point downward ([architecture-principles](../../00-global/architecture-principles.md)):

```text
UI (Composable + ViewModel) → Domain (UseCase, optional) → Data (Repository + DataSource)
```

- **UI layer** — Composable + `ViewModel`. Composables are pure functions of state: no business logic, no direct data access; render UI state and forward user events upward. One `ViewModel` per screen owns UI state as a single immutable `StateFlow`/`State` (never multiple loosely-related mutable fields) and must be unit-testable without Compose.
- **Domain layer** *(optional)* — `UseCase`/Interactor classes. Add one only when two or more ViewModels use the same logic, or when the logic combines two or more repositories. In every other case the ViewModel calls the Repository directly.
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

Packaged per feature. This is the complete tree, read per [folder discipline](../../00-global/architecture-principles.md#folder-discipline):

```text
app/src/main/java/com/example/app/
  App.kt
  MainActivity.kt
  core/
    di/
      NetworkModule.kt
      DatabaseModule.kt
    network/
      CorrelationIdInterceptor.kt
    database/
      AppDatabase.kt
    navigation/
      AppNavigation.kt
      Routes.kt
    ui/
      theme/
        Theme.kt
      components/
        PrimaryButton.kt
    constants/
      NetworkConstants.kt
    error/
      AppErrorScreen.kt
      CrashHandler.kt
    logging/
      ReleaseTree.kt
    utils/
      DateFormatter.kt
  feature/
    orders/
      domain/
        Order.kt
        OrderStatus.kt
        OrderException.kt
        OrderRepository.kt
        CancelOrderUseCase.kt
      data/
        OrderRepositoryImpl.kt
        OrderRemoteDataSource.kt
        OrderLocalDataSource.kt
        OrdersApi.kt
        OrderDto.kt
        OrderDao.kt
        OrderEntity.kt
      presentation/
        OrdersScreen.kt
        OrdersViewModel.kt
        OrdersUiState.kt
        OrderCard.kt
      di/
        OrdersModule.kt
app/src/main/res/values/
  strings.xml
  dimens.xml
app/src/test/java/com/example/app/feature/orders/
  OrdersViewModelTest.kt
app/src/androidTest/java/com/example/app/feature/orders/
  OrdersScreenTest.kt
```

### Packages of a feature

| Package | Files that go in it | Name pattern → example | What never goes in it |
| --- | --- | --- | --- |
| `domain/` | Immutable models and enums the app works with. | `<Entity>.kt`, `<Entity><Concept>.kt` → `Order.kt`, `OrderStatus.kt` | Android, Compose, Retrofit or Room imports. |
| `domain/` | Sealed domain exceptions. | `<Entity>Exception.kt` → `OrderException.kt` | HTTP or platform exceptions. |
| `domain/` | The repository interface. | `<Entity>Repository.kt` → `OrderRepository.kt` | DTOs or Room entities in its methods. |
| `domain/` | One class per use case, only when the rule in [Architecture](#architecture-ui--domain--data-mvvm) calls for it. | `<Verb><Entity>UseCase.kt` → `CancelOrderUseCase.kt` | Calls to a data source. |
| `data/` | The repository implementation, which converts DTOs and Room entities into domain models. | `<Entity>RepositoryImpl.kt` → `OrderRepositoryImpl.kt` | UI state, Composables. |
| `data/` | One data source per external source. | `<Entity>RemoteDataSource.kt`, `<Entity>LocalDataSource.kt` → `OrderRemoteDataSource.kt` | Business rules, domain models. |
| `data/` | The Retrofit interface and its DTOs. | `<Feature>Api.kt`, `<Entity>Dto.kt` → `OrdersApi.kt`, `OrderDto.kt` | Business rules. |
| `data/` | The Room DAO and its table classes. | `<Entity>Dao.kt`, `<Entity>Entity.kt` → `OrderDao.kt`, `OrderEntity.kt` | Business rules. |
| `presentation/` | The screen Composable, one per route. | `<Screen>Screen.kt` → `OrdersScreen.kt` | Business rules, repositories, data sources. |
| `presentation/` | Its ViewModel. | `<Screen>ViewModel.kt` → `OrdersViewModel.kt` | Composables, data sources, DTOs. |
| `presentation/` | The immutable UI state the ViewModel exposes. | `<Screen>UiState.kt` → `OrdersUiState.kt` | Logic. |
| `presentation/` | Composables only this feature uses. | `<Entity><Piece>.kt` → `OrderCard.kt` | A ViewModel, business rules. |
| `di/` | The Hilt module that binds the feature's interfaces to their implementations. | `<Feature>Module.kt` → `OrdersModule.kt` | Logic, app-wide singletons. |

### Packages outside the features

| Package | Files that go in it | Example |
| --- | --- | --- |
| root package | The `@HiltAndroidApp` application and the single activity. | `App.kt`, `MainActivity.kt` |
| `core/di/` | Hilt modules of app-level singletons. | `NetworkModule.kt`, `DatabaseModule.kt` |
| `core/network/` | OkHttp interceptors and shared HTTP setup. No endpoints of a feature. | `CorrelationIdInterceptor.kt` |
| `core/database/` | The Room database class. DAOs and table classes stay in their feature. | `AppDatabase.kt` |
| `core/navigation/` | The Navigation 3 display, its back stack, and the route types. | `AppNavigation.kt`, `Routes.kt` |
| `core/ui/theme/` | `MaterialTheme` and design tokens. | `Theme.kt` |
| `core/ui/components/` | Composables two or more features use. | `PrimaryButton.kt` |
| `core/constants/` | Constants several features use and none owns. | `NetworkConstants.kt` |
| `core/error/` | The uncaught exception handler, the fallback screen, and error types no feature owns. | `CrashHandler.kt`, `AppErrorScreen.kt` |
| `core/logging/` | The Timber trees. | `ReleaseTree.kt` |
| `core/utils/` | Stateless helpers that know no feature. | `DateFormatter.kt` |
| `res/values/` | User-facing strings and dimensions, per [No hardcoded strings or dimensions](#no-hardcoded-strings-or-dimensions). | `strings.xml`, `dimens.xml` |
| `src/test/` | JVM unit tests, in the package of the feature they cover. | `OrdersViewModelTest.kt` |
| `src/androidTest/` | Tests that need a device or emulator. | `OrdersScreenTest.kt` |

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

- **Hilt** for all DI: per-feature modules in `feature/<feature>/di/`, app-level singletons in `core/di/`.

## Navigation

- **Navigation 3** (Compose-first navigation, successor to Navigation Compose) — the app owns the back stack directly as a mutable list of routes.

## Async / reactive

- Kotlin **Coroutines + Flow** (`StateFlow` for ViewModel UI state, `Flow` for repository streams). No RxJava.

## Responsiveness

Builds on [responsive-design](../../00-global/responsive-design.md):

- Use Material 3's `WindowSizeClass` (adaptive layouts) and `BoxWithConstraints` across phone/tablet/foldable sizes — never a fixed `dp` layout assuming one screen size.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- `./gradlew lint` — Android Lint (resource misuse, manifest issues, API-level/performance warnings).
- `./gradlew detekt` — Kotlin static analysis (complexity, style, bug patterns). Both must pass clean.
