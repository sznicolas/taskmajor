# TaskMajor - Quick Start Guide for Hermes

> **Get your Hermes agent connected to TaskMajor in 5 minutes.**

---

## Prerequisites

**Python 3.10 or higher**

```bash
python --version  # Must be 3.10+
```

---

## Installation

```bash
# Quick install
pip install taskmajor

# Or with uv (faster)
uv tool install taskmajor
```

---

## Configuration

### Option 1: stdio transport (Recommended)

Best for local setups. TaskMajor runs as a subprocess.

```yaml
# ~/.hermes/config.yaml

mcp_servers:
  taskmajor:
    command: taskmajor
    args:
      - --transport
      - stdio
      - --profile
      - productivity
      - --taskdata
      - ~/.hermes/tasks
```

### Option 2: streamable-http transport

Best for remote or containerized setups.

**Step 1:** Start TaskMajor server

```bash
taskmajor --profile productivity --transport streamable-http
```

**Step 2:** Add to Hermes config

```yaml
# ~/.hermes/config.yaml

mcp_servers:
  taskmajor:
    url: http://127.0.0.1:8888/mcp
    headers:
      Authorization: Bearer ***
```

---

## Going Further: Profile Composition

### Example 1: Simple - Use a built-in profile

```yaml
# ~/.config/taskmajor-simple/config.yaml
extra_profiles_dir: ~/.config/taskmajor-simple/profiles
profile: simple
```

```yaml
# ~/.config/taskmajor-simple/profiles/simple/manifest.yaml
name: simple
version: 1.0.0
extends: [standard]
```

**Result:** Your agent gets CRUD + agenda + organization, nothing more.

---

### Example 2: Add a UDA

```yaml
# manifest.yaml
name: energy-aware
version: 1.0.0
extends: [standard]

udas:
  - name: energy
    type: string
    label: "Energy Level"
    description: "Energy required: low | medium | high"
    values: [low, medium, high]
```

**Usage in Hermes:**

```yaml
mcp_servers:
  taskmajor:
    command: taskmajor
    args:
      - -c
      - ~/.config/taskmajor-simple
      - --profile
      - energy-aware
```

**Now your agent can:**

```
"Add a task to review the report, energy: high"
"Show me all low energy tasks"
```

---

### Example 3: Add a Context

```yaml
# manifest.yaml
name: contexts
version: 1.0.0
extends: [standard]

udas:
  - name: energy
    type: string
    values: [low, medium, high]

contexts:
  - name: quick
    read_filter: "energy:low"
    write_filter: "energy:low"
    description: "Quick tasks under 15 minutes"
  
  - name: deepwork
    read_filter: "energy:high"
    write_filter: "energy:high"
    description: "Deep focus tasks"
```

**Now your agent can:**

```
"Show me quick tasks"
"What's in my deepwork context?"
```

---

### Example 4: Add a Custom Resource (View)

```yaml
# manifest.yaml
name: custom-views
version: 1.0.0
extends: [productivity]

udas:
  - name: energy
    type: string
    values: [low, medium, high]

resources:
  - uri: "taskmajor://myproject/today"
    name: "Today's Tasks"
    description: "All tasks due today"
    backend:
      function: query_tasks
      params:
        filter: "status:pending due:today"
  
  - uri: "taskmajor://myproject/blockers"
    name: "Blockers"
    description: "High priority tasks overdue"
    backend:
      function: query_tasks
      params:
        filter: "status:pending priority:H due.before:now"
```

**Now your agent can:**

```
"Read the today's tasks resource"
"Are there any blockers?"
```

---

### Example 5: Full GTD Setup

```yaml
# ~/.config/taskmajor-gtd/config.yaml
extra_profiles_dir: ~/.config/taskmajor-gtd/profiles
profile: gtd
```

```yaml
# ~/.config/taskmajor-gtd/profiles/gtd/manifest.yaml
name: gtd
version: 1.0.0
description: "Full GTD workflow with custom reviews"
extends: [productivity]

udas:
  - name: energy
    type: string
    values: [low, medium, high]
  - name: context_type
    type: string
    label: "Context Type"
    values: [deep-work, shallow-work, admin, communication]

contexts:
  - name: quicktasks
    read_filter: "energy:low"
    write_filter: "energy:low"

resources:
  - uri: "taskmajor://gtd/today-review"
    name: "GTD Daily Review"
    description: "Tasks for today's review"
    backend:
      function: query_tasks
      params:
        filter: "status:pending due.before:eod | status:waiting"

prompts:
  - daily_gtd_review
  - weekly_gtd_review
```

```markdown
# prompts/daily_gtd_review.md
# Daily GTD Review

1. What's due today or overdue?
2. What's my energy level?
3. Any waiting tasks to follow up on?
4. What's the most important task today?
```

```markdown
# prompts/weekly_gtd_review.md
# Weekly GTD Review

1. Collect all loose papers, notes, emails
2. Process inbox to zero
3. Review all projects - is next action clear?
4. Review waiting list
5. Review calendar (past and upcoming week)
6. Review contexts - any stale tasks?
7. Plan the upcoming week
```

```yaml
# ~/.hermes/config.yaml
mcp_servers:
  taskmajor:
    command: taskmajor
    args:
      - -c
      - ~/.config/taskmajor-gtd
      - --profile
      - gtd
      - --transport
      - stdio
```

**Now your agent can:**

```
"Help me do my daily GTD review"
"Run my weekly review"
"Add a task: call John about the contract, energy: medium, context_type: communication"
```

---

## Quick Reference

### Available Built-in Profiles

| Profile | Description |
|---------|-------------|
| `minimal` | CRUD only |
| `standard` | CRUD + agenda + organization |
| `productivity` | GTD with energy levels and reviews |
| `project-mgmt` | Sprint planning and effort tracking |

### Common Args

```bash
--profile NAME          # Which profile to use
--transport TYPE       # stdio, sse, streamable-http
--taskdata PATH        # Task data directory
--sync-local-dir PATH  # Local sync directory
--port PORT           # Server port (default: 8888)
```

---

## Verification

```bash
# 1. Check installation
taskmajor --version

# 2. Check profile loads
taskmajor -c /path/to/config --profile myprofile 2>&1 | grep "Loaded manifest"

# 3. Test with Hermes agent
# In Hermes: "Add a test task" → should work
```

---

*Version: TaskMajor 1.0.2*

