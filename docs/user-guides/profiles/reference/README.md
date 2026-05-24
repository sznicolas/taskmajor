<!-- AUTO-GENERATED - Do not edit manually -->

> **AUTO-GENERATED** — Regenerate: `python tools/generate_profile_docs.py`

---


# Profiles

Profiles define what your agent can do: which tools it can call, what views it has
access to, and how it should behave. Pick a built-in profile to get started, or
[compose your own](../profile-system.md).

## Built-in profiles

| Profile | Command | Description | Tools | User Attributes |
|---|---|---|---|---|
| **[productivity](productivity/README.md)** | `taskmajor --profile productivity` | Structured workflow with reviews, dashboards, and tags. | 18 | 1 | [→](productivity/README.md) |
| **[project-mgmt](project-mgmt/README.md)** | `taskmajor --profile project-mgmt` | Advanced tracking with estimates, ownership, and dependencies. | 18 | 3 | [→](project-mgmt/README.md) |
| **[minimal](minimal/README.md)** | `taskmajor --profile minimal` | Lightweight demo for testing and onboarding. | 9 | 0 | [→](minimal/README.md) |
| **[standard](standard/README.md)** | `taskmajor --profile standard` | Universal task organization without imposed methodology. | 17 | 0 | [→](standard/README.md) |
| **[base](base/README.md)** | `taskmajor --profile base` | Minimal task CRUD foundation. | 6 | 0 | [→](base/README.md) |

## Inheritance

```mermaid
flowchart TD
  base[base] --> minimal[minimal]
  base[base] --> standard[standard]
  standard[standard] --> productivity[productivity]
  standard[standard] --> project_mgmt[project-mgmt]
```

## Create your own

Point `-c` at a workspace directory containing a `profiles/` subfolder. Each profile extends a built-in — no files to copy.

→ [Custom profiles guide](../profile-system.md)

## Full reference

- [base](base/README.md)
  - [minimal](minimal/README.md)
  - [standard](standard/README.md)
    - [productivity](productivity/README.md)
    - [project-mgmt](project-mgmt/README.md)
