---
tags: [angular, testing]
---

# Testing — Angular

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md) and [web-conventions](../web-conventions.md#testing).

## Stack

- **Jest** as the test runner (not the CLI's Jasmine/Karma default).
- **Angular Testing Library** for component tests.
- **`HttpTestingController`** (Angular's built-in) to mock HTTP calls instead of mocking `HttpClient` directly.
- Run them with `pnpm test`.

## Structure — Given-When-Then

Nested with `describe`, expectation in the innermost `it`:

```typescript
describe("given an order with no items", () => {
  describe("when submitting the order", () => {
    it("then shows a validation error", async () => {
      // Given
      await render(OrderFormComponent, { inputs: { order: { items: [] } } });

      // When
      await userEvent.click(screen.getByRole("button", { name: /submit/i }));

      // Then
      expect(screen.getByText(/order has no items/i)).toBeInTheDocument();
    });
  });
});
```

## Mocking

- Override providers in `TestBed.configureTestingModule` for injected services/API abstract classes, and use `HttpTestingController` to intercept and assert on HTTP calls.
