---
tags: [spring-boot, documentation, sources]
---

# Sources — Spring Boot

Curated index of this stack's own official documentation — the vetted entry points to consult first, instead of rediscovering them from scratch on every project. Every link below points to the vendor/maintainer's own official docs (or the relevant RFC/spec). What counts as a source, and how to add one that isn't listed here: [sources-policy](../../00-global/sources-policy.md).

## Official domains

- For this stack, official means: `docs.spring.io` (Spring Boot, Spring Data, Spring Security, Spring Framework) and each library's own docs domain listed below.

## Spring Boot

- Official reference documentation entry point: <https://docs.spring.io/spring-boot/index.html>
- Maven plugin reference (packaging, running, build-info generation): <https://docs.spring.io/spring-boot/maven-plugin/>

## Spring AOP

- Aspect oriented programming with Spring (`@Aspect`, `@Around`): <https://docs.spring.io/spring-framework/reference/core/aop.html>

## Spring Security

- OAuth2 Resource Server reference (JWT/opaque bearer token validation against any OIDC-compliant identity provider): <https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/index.html>
- Method security reference (`@PreAuthorize`, `@PostAuthorize`): <https://docs.spring.io/spring-security/reference/servlet/authorization/method-security.html>

## Spring Data JPA

- Reference docs for repository interfaces, query methods, and `JpaRepository`: <https://docs.spring.io/spring-data/jpa/reference/>

## Spring Data Redis / Caching

- Spring Data Redis reference docs: <https://docs.spring.io/spring-data/redis/reference/>
- Spring Boot caching reference (`@Cacheable`, cache provider auto-detection incl. Redis): <https://docs.spring.io/spring-boot/reference/io/caching.html>

## Bean Validation / Jakarta Validation

- Spring Framework's Bean Validation integration guide (`@Valid`, `LocalValidatorFactoryBean`, method validation): <https://docs.spring.io/spring-framework/reference/core/validation/beanvalidation.html>
- Jakarta Bean Validation 3.0 specification: <https://jakarta.ee/specifications/bean-validation/3.0/>

## Flyway

- Official Redgate Flyway documentation (migrations, versioned scripts, schema history): <https://documentation.red-gate.com/flyway>

## springdoc-openapi

- Official documentation (OpenAPI 3 + Swagger UI for Spring Boot): <https://springdoc.org/>

## JUnit 5

- Official JUnit user guide (Jupiter, Platform, Vintage): <https://docs.junit.org/current/user-guide/>

## Mockito

- Official Mockito site: <https://site.mockito.org/>

## AssertJ

- Official documentation home: <https://assertj.github.io/doc/>

## Testcontainers for Java

- Official documentation home: <https://testcontainers.com/>
- Postgres module: <https://java.testcontainers.org/modules/databases/postgres/>

## SLF4J + Logback

- SLF4J user manual: <https://www.slf4j.org/manual.html>
- Logback manual: <https://logback.qos.ch/manual/index.html>

## Checkstyle

- Official Checkstyle documentation (checks, configuration, rules): <https://checkstyle.sourceforge.io/>
- Apache Maven Checkstyle Plugin documentation: <https://maven.apache.org/plugins/maven-checkstyle-plugin/>

## SpotBugs

- Official documentation home: <https://spotbugs.github.io/>

## PMD

- Official documentation home: <https://pmd.github.io/>

## RFC 7807

- Problem Details for HTTP APIs — note: obsoleted by RFC 9457, worth checking if the newer RFC should be adopted instead: <https://www.rfc-editor.org/rfc/rfc7807>
