# UDAs Reference

User-Defined Attributes (UDAs) extend TaskWarrior tasks with custom fields. They are declared in a profile manifest and written to `.taskrc` at server startup.

## Summary

Each UDA entry in `manifest.yaml` supports these fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `str` | ✅ | Attribute name (used in task data and filters) |
| `type` | `str` | ✅ | Data type: `string`, `numeric`, `date`, or `duration` |
| `label` | `str` | ✅ | Human-readable label shown in TaskWarrior output |
| `description` | `str` | — | Free-text description of the attribute's purpose |
| `values` | `list[str]` | — | Allowed values (only for `string` type) |
| `default` | `str \| int` | — | Default value applied to new tasks |

---

## UDA Types

### `string`

Free-form or constrained text value. Add `values` to restrict the field to an enumerated set.

```yaml
udas:
  - name: energy
    type: string
    label: "Energy"
    description: "Energy level required: low | medium | high"
    values: [low, medium, high]
    default: medium
```

```yaml
udas:
  - name: owner
    type: string
    label: "Owner"
    description: "Person responsible for this task."
```

---

### `numeric`

Integer or decimal value. No `values` restriction is supported for numeric UDAs.

```yaml
udas:
  - name: estimate
    type: numeric
    label: "Estimate (hours)"
    description: "Estimated effort in hours."
```

```yaml
udas:
  - name: story_points
    type: numeric
    label: "Story Points"
    default: 1
```

---

### `date`

A date or datetime value, stored as a TaskWarrior ISO timestamp.

```yaml
udas:
  - name: reviewed_on
    type: date
    label: "Last Reviewed"
    description: "Date the task was last reviewed."
```

---

### `duration`

A TaskWarrior duration value (e.g. `30min`, `2h`, `P1D`).

```yaml
udas:
  - name: time_spent
    type: duration
    label: "Time Spent"
    description: "Actual time spent on this task."
```

---

## Inheritance Rules

UDAs follow union semantics across the profile extends chain:

- A child profile **inherits** all UDAs from its parent.
- If a child re-declares a UDA with the **same `name`**, the `type` must be identical — a type mismatch is a configuration error and causes profile loading to fail.
- If a parent declares an explicit `values` list, a child **may not add new values** — it can only keep the list identical or restrict it to a subset.
- If a parent has **no `values` list**, a child may freely introduce one (a legitimate restriction).

These checks are enforced at profile load time by `ProfileManager`.

---

## Example: Full Profile Block

```yaml
udas:
  # Constrained string
  - name: energy
    type: string
    label: "Energy"
    description: "Energy required: low | medium | high"
    values: [low, medium, high]
    default: medium

  # Numeric effort estimate
  - name: estimate
    type: numeric
    label: "Estimate (hours)"
    description: "Estimated effort in hours."

  # Date last reviewed
  - name: reviewed_on
    type: date
    label: "Last Reviewed"

  # Sprint identifier
  - name: sprint
    type: string
    label: "Sprint"
    description: "Sprint name (e.g. Sprint-42)."
```

---

## Runtime Management

UDAs can also be created and deleted at runtime using the `add_uda` and `delete_uda` tools:

```python
# Add at runtime
add_uda(UdaConfig(name="complexity", type="numeric", label="Complexity"))

# Remove at runtime
delete_uda(name="complexity")
```

The current list of active UDAs is accessible via `get_udas()` or `taskmajor://config/schema`.

---

## Built-in UDA: `energy`

The `energy` UDA (declared in the `productivity` profile) is the reference example of a constrained string UDA:

| Property | Value |
|----------|-------|
| `name` | `energy` |
| `type` | `string` |
| `label` | `Energy` |
| `values` | `low`, `medium`, `high` |
| `default` | `medium` |

---

## See Also

- [Tools Reference](tools.md) — `add_uda`, `delete_uda`, `get_udas`
- [Resources Reference](resources.md) — `taskmajor://config/schema`
- [Profile System](profile-system.md) — Declaring UDAs in `manifest.yaml`
- [Profile Composition Rules](profile-composition.md) — UDA inheritance and validation rules
