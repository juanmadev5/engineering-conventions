---
tags: [aspnet-core, architecture]
---

# Architecture Principles — ASP.NET Core

## Vertical Slice Architecture

Organize code by feature and then by operation. See the [project layout](aspnet-core.md#project-structure) for an example and [where each thing goes](aspnet-core.md#where-each-thing-goes) for the folder rules.

- A feature controller handles routing, binding and HTTP status codes. Inject the operation it calls through the constructor.
- Keep the operation, its request and response DTOs, and any operation-specific validation or mapping together.
- **Every injected dependency has an interface from the first implementation** — operations, repositories and external clients alike. Data access goes through a repository interface owned by the feature, never through `AppDbContext` in an operation.
- Put rules shared by operations on the feature model. For example, test whether an order can be cancelled directly on the order without starting an HTTP server or database. Exercise database queries and writes in integration tests.
- Keep types used by several operations in their feature, even when other features use them too. Move a contract or infrastructure component into a shared location only when several features rely on it and none of them owns it.

- **Wrap external systems behind a boundary**: never let an external API's, payment gateway's, or third-party SDK's own field names, shapes, or error codes leak past the layer that talks to it. Define a model this app owns and convert at the edge — if the external service changes its contract, only the conversion code changes, not every consumer across the app.

```csharp
  // Bad — the payment provider's response shape leaks into application code
  public class OrderService
  {
      public async Task ConfirmPaymentAsync(Guid orderId)
      {
          var response = await _stripeClient.GetPaymentIntentAsync(orderId.ToString());
          if (response.status == "succeeded") { /* ... */ } // provider's own field/values
      }
  }

  // Good — a boundary converts the provider's shape into a type this app owns
  public interface IPaymentGateway
  {
      Task<PaymentResult> GetPaymentResultAsync(Guid orderId);
  }

  public class StripePaymentGateway : IPaymentGateway
  {
      public async Task<PaymentResult> GetPaymentResultAsync(Guid orderId)
      {
          var response = await _stripeClient.GetPaymentIntentAsync(orderId.ToString());
          return response.status switch
          {
              "succeeded" => PaymentResult.Succeeded,
              "requires_payment_method" => PaymentResult.Failed,
              _ => PaymentResult.Pending,
          };
      }
  }
```

- **Make invalid states unrepresentable**: design types so a value that shouldn't exist can't be constructed, instead of relying on runtime checks scattered across the app. If a field is only meaningful once an order is paid, model a dedicated `PaidOrder` where that field is non-nullable, instead of a nullable field on `Order` that every consumer has to null-check and guess about.

```csharp
  // Bad — PaidAt is nullable on every Order, every consumer must guess/null-check
  public class Order
  {
      public OrderStatus Status { get; set; }
      public DateTime? PaidAt { get; set; }
  }

  // Good — a paid order is its own type where PaidAt is guaranteed to exist
  public record PendingOrder(Guid Id, IReadOnlyList<OrderItem> Items);
  public record PaidOrder(Guid Id, IReadOnlyList<OrderItem> Items, DateTime PaidAt);
```
