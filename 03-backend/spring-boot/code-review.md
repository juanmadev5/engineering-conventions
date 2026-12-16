---
tags: [spring-boot, code-review]
---

# Code Review — Spring Boot

Stack-specific additions to [code-review](../../00-global/code-review.md) and [backend-conventions](../backend-conventions.md#code-review--backend).

## Performance

- Hibernate lazy-loading traps triggering N+1 queries.

## Security

- String-concatenated JPQL/native queries instead of `@Param`-bound queries or `Specification`s.
- Missing or incorrect `@PreAuthorize`/method-security checks per endpoint/resource.
- Secrets/credentials committed in `application.yml`.
- Request DTOs missing Bean Validation annotations.
- CORS misconfiguration on the Spring Security filter chain.

## Anti-patterns

- JPA persistence entities returned straight from a controller instead of a response DTO:

```java
// Bad
@GetMapping("/{id}")
public Customer get(@PathVariable UUID id) {
    return customerRepository.findById(id).orElseThrow();
}

// Good
@GetMapping("/{id}")
public CustomerResponse get(@PathVariable UUID id) {
    return getCustomer.execute(id);
}
```

- Enums persisted with `EnumType.ORDINAL` instead of `EnumType.STRING`:

```java
// Bad
@Enumerated(EnumType.ORDINAL)
private OrderStatus status;

// Good
@Enumerated(EnumType.STRING)
private OrderStatus status;
```
