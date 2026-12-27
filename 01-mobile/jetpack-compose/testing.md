---
tags: [jetpack-compose, testing]
---

# Testing — Jetpack Compose

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md).

## Stack

- **JUnit** for logic/ViewModel tests, **Compose UI Testing** (`createComposeRule`) for Composables, **Turbine** for asserting on `Flow`/`StateFlow` emissions instead of manual `collect` boilerplate.
- **MockK** for mocking — it handles `final` classes, `object`s, and coroutines without extra workarounds.
- Run the JVM tests (`src/test/`) with `./gradlew test`, and the ones that need a device or emulator (`src/androidTest/`, where the Composable tests live) with `./gradlew connectedAndroidTest`.

## Structure — Given-When-Then

- In `src/test/`, backtick-quoted test names reading as `` `given <context>, when <action>, then <outcome>`() ``, with the three comment blocks inside:

```kotlin
@Test
fun `given a shipped order, when cancelling, then throws NotCancellable`() {
    // Given
    val shippedOrder = Order(id = "ORD-001", status = OrderStatus.SHIPPED)

    // When
    val act = { shippedOrder.cancel() }

    // Then
    assertThrows<OrderException.NotCancellable> { act() }
}
```

- In `src/androidTest/`, names read as `given_<context>_when_<action>_then_<outcome>`: Android's DEX format does not accept the commas of the backtick form.

## Mocking

- ViewModel dependencies arrive via Hilt constructor injection.
- Composable tests (`createComposeRule`) supply a fake/mocked `StateFlow` of UI state directly; the ViewModel's own logic has its separate unit test.
