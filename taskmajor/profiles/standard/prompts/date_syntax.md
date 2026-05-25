# Date Syntax

Use this prompt before setting any TaskWarrior date.

## Hard rules
- Always call `resolve_date` before using a date in `add_task` or `update_task`.
- Always call `validate_date` when the date came from user input.
- Never use `today+9h30m` style syntax; use `today+570min` or `today+9.5h`.

## Common expressions
- `today`, `tomorrow`, `friday`
- `eod`, `eow`, `eom`
- `now+2h`, `today+3d`, `now+1w`
- `P2W`, `PT3H`

## Precision
- Use `now` for relative precision.
- Use `today` for day-based dates.
- Check `taskmajor://now` when timezone matters.
