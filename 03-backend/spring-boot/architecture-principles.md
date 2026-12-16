---
tags: [spring-boot, architecture]
---

# Architecture Principles — Spring Boot

## Vertical Slice Architecture

Organize code by feature and then by operation. See the [project layout](spring-boot.md#project-structure) for an example and [where each thing goes](spring-boot.md#where-each-thing-goes) for the package rules.

- A feature controller handles routing, binding and HTTP status codes. Inject the operation it calls through the constructor.
- Keep the operation, its request and response DTOs, and any operation-specific validation or mapping together. The service defines the [transaction boundary](spring-boot.md#service-transactions) for its repository calls.
- **Every injected dependency has an interface from the first implementation** — operations, repositories and external clients alike. Data access goes through a repository interface owned by the feature.
- Put rules shared by operations on the feature model. For example, test whether an order can be cancelled directly on the order without starting an HTTP server or database. Exercise database queries and writes in integration tests.
- Keep types used by several operations in their feature, even when other features use them too. Move a contract or infrastructure component into a shared location only when several features rely on it and none of them owns it.

- **Wrap external systems behind a boundary**: never let an external API's, payment gateway's, or third-party SDK's own field names, shapes, or error codes leak past the layer that talks to it. Define a model this app owns and convert at the edge — if the external service changes its contract, only the conversion code changes, not every consumer across the app.

```java
  // Bad — the payment provider's response shape leaks into application code
  @Service
  public class OrderService {
      public void confirmPayment(UUID orderId) {
          var response = stripeClient.getPaymentIntent(orderId.toString());
          if ("succeeded".equals(response.getStatus())) { /* ... */ } // provider's own field/values
      }
  }

  // Good — a boundary converts the provider's shape into a type this app owns
  public interface PaymentGateway {
      PaymentResult getPaymentResult(UUID orderId);
  }

  @Service
  public class StripePaymentGateway implements PaymentGateway {
      public PaymentResult getPaymentResult(UUID orderId) {
          var response = stripeClient.getPaymentIntent(orderId.toString());
          return switch (response.getStatus()) {
              case "succeeded" -> PaymentResult.SUCCEEDED;
              case "requires_payment_method" -> PaymentResult.FAILED;
              default -> PaymentResult.PENDING;
          };
      }
  }
```

- **Make invalid states unrepresentable**: design types so a value that shouldn't exist can't be constructed, instead of relying on runtime checks scattered across the app. If a field is only meaningful once an order is paid, model a dedicated `PaidOrder` where that field is non-optional, instead of a nullable field on `Order` that every consumer has to null-check and guess about.

```java
  // Bad — paidAt is nullable on every Order, every consumer must guess/null-check
  public class Order {
      private OrderStatus status;
      private Instant paidAt; // null until paid
  }

  // Good — a paid order is its own type where paidAt is guaranteed to exist
  public record PendingOrder(UUID id, List<OrderItem> items) {}
  public record PaidOrder(UUID id, List<OrderItem> items, Instant paidAt) {}
```
