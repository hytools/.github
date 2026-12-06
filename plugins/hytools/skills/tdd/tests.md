# Good and bad tests

Adapted from mattpocock/skills (MIT) for HyTools. The examples are Rust; the
rules hold in any language.

## Structure: given, when, then

Every new test has three blocks, marked with comments:

- `// given`: the state before, built through the public API (or a fixture).
- `// when`: exactly one action, the behaviour under test.
- `// then`: what a caller can observe afterwards.

When the action itself is the assertion, write `// when / then` over that one
statement. A test that needs two `when` blocks is two tests.

Tests written before this workflow don't have the comments; leave them as they
are unless you change them.

The ticket's acceptance criteria are written the same way
(*Given ... When ... Then ...*), so each criterion becomes one test.

## Good: behaviour through the public interface

```rust
// Domain seam: plain #[test], microseconds
#[test]
fn a_rule_on_hypixel_rank_matches_only_that_rank() {
    // given
    let rule = Condition::Rank(Rank::MvpPlus);

    // when
    let matched = rule.matches(&player_with_rank(Rank::Vip));

    // then
    assert!(!matched);
}
```

```rust
// Whole-service seam: HTTP in, observable result out
#[tokio::test]
async fn a_created_rule_can_be_read_back() {
    // given
    let app = test_app().await;

    // when
    let rule = json!({"role_id": "7", "condition": {"rank": "MVP_PLUS"}});
    let created = app.post("/v1/guilds/100/rules", rule).await;

    // then
    assert_eq!(created.status(), StatusCode::CREATED);
    let rules = app.get("/v1/guilds/100/rules").await.json().await;
    assert_eq!(rules[0]["role_id"], "7");
}
```

Characteristics: tests what a caller cares about, uses only the public API,
survives refactors, the name says *what*, not *how*, one logical assertion.

## Bad: implementation details

```rust
// BAD: bypasses the interface to verify
#[tokio::test]
async fn create_inserts_row() {
    app.post("/v1/guilds/100/rules", body).await;
    let count: i64 = sqlx::query_scalar("select count(*) from rule")
        .fetch_one(&db)
        .await
        .unwrap();
    assert_eq!(count, 1);
}
// GOOD: create, then read it back through the API
```

## Bad: tautological

```rust
// BAD: recomputes the expected value the way the code does
assert_eq!(render(&format, &values), format.replace("{name}", &values.name));
// GOOD: an independent literal
assert_eq!(render(&format, &values), "[MVP+] Notch");
```

Red flags: faking your own modules, testing private functions, asserting call
counts or order, a test breaking on refactor without a behaviour change, a name
that describes *how*.
