---
tags: [react, testing]
---

# Testing — React

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md) and [web-conventions](../web-conventions.md#testing).

## Stack

- **Vitest** as the test runner.
- **React Testing Library** for component tests.
- **MSW (Mock Service Worker)** to intercept HTTP calls at the network level instead of mocking `axios` directly.
- Run them with `pnpm test`.

## Structure — Given-When-Then

Nested with `describe`, expectation in the innermost `it`:

```typescript
describe("given an order with no items", () => {
  describe("when submitting the order", () => {
    it("then shows a validation error", async () => {
      // Given
      render(<OrderForm order={{ items: [] }} />);

      // When
      await userEvent.click(screen.getByRole("button", { name: /submit/i }));

      // Then
      expect(screen.getByText(/order has no items/i)).toBeInTheDocument();
    });
  });
});
```

## Mocking

- **Hook unit tests** (`renderHook`): pass a fake/mock through the hook's injected API interface parameter (defaulting to the real implementation in production). Use `vi.mock(...)` only for internal modules/hooks not passed as parameters. Form validation is asynchronous — wait with `waitFor`.
- **HTTP service & component integration tests**: use **MSW** handlers to mock network responses rather than stubbing `axios`.
