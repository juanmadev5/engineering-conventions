---
tags: [jetpack-compose, testing]
---

# Testing — Jetpack Compose

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md).

## Stack

- **JUnit** for logic/ViewModel tests, **Compose UI Testing** (`createComposeRule`) for Composables, **Turbine** for asserting on `Flow`/`StateFlow` emissions instead of manual `collect` boilerplate.
- **MockK** for mocking — Kotlin-idiomatic choice over Mockito (handles `final` classes, `object`s, and coroutines cleanly without extra workarounds).

## Structure — Given-When-Then

- Backtick-quoted test names reading as `` `given <context>, when <action>, then <outcome>`() ``, with the three comment blocks inside:

```kotlin
@Test
fun `given order has no items, when processing, then throws IllegalStateException`() {
    // Given
    val order = Order(items = emptyList())
    val sut = OrderService(repositoryMock)

    // When
    val act = { sut.processOrder(order) }

    // Then
    assertThrows<IllegalStateException> { act() }
}
```

## Mocking

- ViewModel dependencies arrive via Hilt constructor injection.
- Composable tests (`createComposeRule`) supply a fake/mocked `StateFlow` of UI state directly; the ViewModel's own logic has its separate unit test.
