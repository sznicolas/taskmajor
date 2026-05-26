# Profiles

A profile is a declarative workflow definition. It controls what an agent can do (tool whitelist), what data structures exist (UDAs, contexts), what views are available (resources), and how the agent should behave (instructions, prompts).

Source: `taskmajor/profiles/`

## User Profiles (after pip install)

Users can create custom profiles that extend built-ins **without modifying the package**. The simplest workflow is a workspace directory:

```
~/.config/myproject/
  config.yaml          # profile: myprofile, transport: stdio
  profiles/
    myprofile/
      manifest.yaml    # extends: [standard]
      instructions/
        010_context.md
```

```bash
taskmajor -c ~/.config/myproject
```

`-c <dir>` auto-detects `config.yaml` and `profiles/` inside the directory. The custom profile resolves `extends: [standard]` from the built-in package — no copying required.

### Profile Search Order (4 tiers)

1. **Absolute path** — if the profile string is an absolute filesystem path
2. **`extra_profiles_dir`** — from `--profiles-dir`/`-D` CLI or auto-detected `<workspace>/profiles/`
3. **User config dir** — `~/.config/taskmajor/profiles/<name>/`
4. **Built-in package** — `taskmajor/profiles/<name>/`

`extra_profiles_dir` can also be set in `config.yaml` for Docker / no-CLI setups.

## Inheritance Chain

```
base  →  minimal
      →  standard  →  productivity
                   →  project-mgmt
```

Each child inherits and extends its parent. Instructions and prompts accumulate across the chain.

## Built-In Profiles

| Profile | Extends | Purpose |
|---|---|---|
| `base` | — | Minimal CRUD plus shared capture workflow prompt |
| `minimal` | base | Same as base, explicit minimal scope |
| `standard` | base | Universal: adds stats, date tools, metadata, and prompt guides for dates/org/reviews/sync |
| `productivity` | standard | GTD-inspired: adds UDAs, a prompt library for capture/organization/reviews, and daily/weekly review resources |
| `project-mgmt` | standard | Advanced PM: adds sprint planning, effort analytics, blockers queue |

Shared built-in prompt names now include: `capture_workflow`, `organization_guide`, `date_syntax`, `context_tags`, `review_workflow`, `sync_workflow`, `error_reporting`, `energy_uda`, plus profile-specific prompts like `daily_review` and `weekly_review`.

| `base` | — | Minimal CRUD plus shared capture workflow prompt |
| `minimal` | base | Same as base, explicit minimal scope |
| `standard` | base | Universal: adds stats, date tools, metadata, and prompt guides for dates/org/reviews/sync |
| `productivity` | standard | GTD-inspired: adds UDAs, a prompt library for capture/organization/reviews, and daily/weekly review resources |
| `project-mgmt` | standard | Advanced PM: adds sprint planning, effort analytics, blockers queue |

Shared built-in prompt names now include: `capture_workflow`, `organization_guide`, `date_syntax`, `context_tags`, `review_workflow`, `sync_workflow`, `error_reporting`, `energy_uda`, plus profile-specific prompts like `daily_review` and `weekly_review`.
## Profile File Structure

```
profiles/<name>/
  manifest.yaml          # declarative definition
  instructions/          # .md files loaded as agent instructions
    010_objective.md
    020_workflow.md
    ...
  prompts/               # optional; named prompts (e.g. daily_review.md)
```

## manifest.yaml Structure

```yaml
name: profile-name
version: 1.0.0
description: "..."
extends: [base]          # parent profiles, resolved recursively

tools:                   # whitelist — only these are registered
  - query_tasks
  - add_task

udas:                    # User Defined Attributes added to TaskWarrior
  - name: energy
    type: enum            # enum | string | numeric | date
    label: "Energy Level"
    values: [low, medium, high]
    default: medium

contexts:                # TaskWarrior context filters
  - name: work
    read_filter: "project:Work"
    write_filter: "project:Work"

resources:               # read-only views declared declaratively
  - uri: "taskmajor://agenda/today"
    name: "Today's Agenda"
    description: "..."
    backend:
      function: query_tasks   # must be in ALLOWED_BACKENDS
      params:
        filter: "status:pending due.before:eod"

prompts:
  # String entries are documentation-only — prompts are loaded automatically
  # by scanning the profile's prompts/ directory for *.md files.
  - daily_review

  # Dict form: explicitly declares a prompt from a specific file path
  # (overrides any same-named file from the filesystem scan).
  # - name: code_review
  #   file: prompts/code_review.md
```

## Skills

Skills are `.md` files in `instructions/` that teach the agent a specific behavior within the profile context. Unlike generic instructions, a skill describes a concrete workflow the agent can execute on request.

Examples: GTD weekly review procedure, sprint planning sequence, daily standup preparation.

Skills are not yet formalized as a separate construct — they live as instruction files with a focused, action-oriented scope. A future `skills/` subdirectory per profile may be introduced to distinguish them from ambient instructions.

## Resource Composition

Child profiles can override or merge parent resources using `merge: true`. URI uniqueness is validated across the full profile chain at startup.

## See Also

- [Architecture](ARCHITECTURE.md) — how profiles integrate into the system, initialization flow
- [Architectural Decisions](ADRs.md) — ADR-001 (profile inheritance), ADR-002 (tool whitelisting)
- [MCP Interface](MCP_INTERFACE.md) — tools and resources that profiles declare and whitelist
