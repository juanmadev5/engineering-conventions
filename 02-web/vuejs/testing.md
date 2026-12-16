---
tags: [vuejs, testing]
---

# Testing — Vue.js

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md) and [web-conventions](../web-conventions.md#testing).

## Stack

- **Vitest** as the test runner.
- **Vue Test Utils** for component tests (or `@testing-library/vue` where role/text queries fit better than raw `mount`).
- **MSW (Mock Service Worker)** to intercept HTTP calls at the network level instead of mocking `fetch`/`axios` directly.

## Structure — Given-When-Then

Nested with `describe`, expectation in the innermost `it`:

```typescript
describe("given an order with no items", () => {
  describe("when submitting the order", () => {
    it("then shows a validation error", async () => {
      // Given
      const wrapper = mount(OrderForm, { props: { order: { items: [] } } });

      // When
      await wrapper.get("button[type=submit]").trigger("click");

      // Then
      expect(wrapper.text()).toContain("Order has no items");
    });
  });
});
```

## Mocking

- **Composable unit tests**: pass a fake/mock through the composable's injected API interface parameter (defaulting to the real implementation in production). Use `vi.mock(...)` only for internal modules/composables not passed as parameters.
- **HTTP service & component integration tests**: use **MSW** handlers to mock network responses rather than stubbing `fetch`/`axios`.
- A composable holding a form runs inside a mounted component and waits for validation through one shared helper (`settleForm`), because VeeValidate debounces validation so flushing promises alone isn't enough.
