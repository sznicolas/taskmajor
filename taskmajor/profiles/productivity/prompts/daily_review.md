# Daily Review

**CRITICAL: Make decisions, not just counts.** A daily review ends with one clear next action.

## Steps
1. `query_tasks(filters={"status":"pending","due_before":"now"}, sort=["due"])` → overdue items; reschedule, recommit, or delete stale tasks.
2. `query_tasks(filters={"status":"pending","due_before":"eod"}, sort=["priority","due"])` → today’s work; check capacity and defer anything unrealistic.
3. `query_tasks(filters={"project":"Inbox","status":"pending"})` → triage the Inbox.
4. If tasks expose `energy`, prefer tasks that match the user’s current capacity.
5. `next_task()` → candidate recommendation; override it when overdue reality or energy fit says otherwise.

## Output Format
📅 OVERDUE
• {description} — {decision}

📋 TODAY
• {description}
• Capacity: {note}

📥 INBOX
• {count} items awaiting triage

💡 NEXT
• {description} — {why_now}

Example: “3 overdue tasks; rescheduled 2, deleted 1. Today is full, so the next action is the 10-minute low-energy phone call.”

See tool: `next_task`
