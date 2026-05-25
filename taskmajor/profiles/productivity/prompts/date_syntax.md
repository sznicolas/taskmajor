# Date Syntax

**CRITICAL: Always call `resolve_date` before using dates.** TaskWarrior accepts natural anchors, relative offsets, and ISO 8601 durations, but syntax is picky.

| Type | Examples |
|---|---|
| Anchors | `today`, `now`, `yesterday`, `tomorrow`, `monday`-`sunday`, `sod`, `sow`, `som`, `eod`, `eow`, `eom` |
| Relative | `now+2h`, `today+3d`, `today+2w`, `today+1mo` |
| ISO 8601 | `PT3H`, `P2W`, `P1M`, `P1Y`, `now+P2W` |

Notes:
- Decimal hours work: `today+9.5h`
- Mixed compact offsets may break: `today+9h30m` is broken; prefer `today+9.5h` or a resolved ISO datetime.
- “Friday at 5pm” → `now+friday+17h`
- Two-week sprint end → `now+P2W`

Examples:
- Due by end of month → `eom`
- Follow up in 3 hours → `now+PT3H`
- Schedule something tomorrow morning → `tomorrow+9h`

See tool: `resolve_date`
