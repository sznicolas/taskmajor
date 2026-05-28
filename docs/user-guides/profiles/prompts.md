# Prompts Reference

Prompts are pre-written instruction snippets that agents can request by name. They are declared in a profile's `prompts/` directory and exposed to the agent via the MCP protocol.

## Summary

| Prompt | Profile | Description |
|--------|---------|-------------|
| `capture_workflow` | `base`, `productivity` | Task lifecycle and capture decisions |
| `date_syntax` | `standard`, `productivity` | TaskWarrior date expression syntax |
| `context_tags` | `standard`, `productivity` | Using `+@` context tags |
| `organization_guide` | `standard`, `productivity` | Project/priority triage guidance |
| `review_workflow` | `standard` | Stats-driven review and dashboard workflow |
| `energy_uda` | `standard`, `productivity` | Using the `energy` UDA |
| `error_reporting` | `standard` | How to use `report_error` |
| `sync_workflow` | `standard`, `productivity` | TaskWarrior sync guidance |
| `help` | `productivity` | General help and command overview |
| `daily_review` | `productivity` | Daily review workflow |
| `weekly_review` | `productivity` | Weekly review workflow |
| `sprint_planning` | `project-mgmt` | Sprint planning process |
| `project_status` | `project-mgmt` | Project status reporting |

---

## Declaration

### Auto-discovery (recommended)

Prompts are auto-discovered from the `prompts/` subdirectory of a profile — no manifest key needed. Any `.md` file in that directory becomes an available prompt, with the filename (without extension) as the prompt name.

```
my-profile/
├── manifest.yaml
└── prompts/
    ├── my_workflow.md      # → prompt name: "my_workflow"
    └── planning.md         # → prompt name: "planning"
```

### Explicit declaration

To declare a prompt with an explicit file path (useful when the file lives outside `prompts/`), use the dict form in `manifest.yaml`:

```yaml
prompts:
  - name: sprint_planning
    file: prompts/sprint_planning.md
```

> **Note**: String-only entries (e.g. `- daily_review`) are not processed by the loader. Always use either auto-discovery or the dict form.

---

## Inheritance

When a child profile declares a prompt with the same `name` as a parent prompt, the child's version replaces the parent's. See [Profile Composition Rules](profile-composition.md) for details.

---

## See Also

- [Profile System](profile-system.md) — Declaring prompts in `manifest.yaml`
- [Profile Composition Rules](profile-composition.md) — Prompt inheritance and override semantics
- [Tools Reference](tools.md) — Callable operations
- [Resources Reference](resources.md) — Read-only data views
