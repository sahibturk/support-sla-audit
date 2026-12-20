# Which tickets actually missed SLA?

T01 took 64½ hours to close. Only 90 minutes counted against the support team. T03 closed the same afternoon and still missed its target by a minute.

Download and unzip the repository, then open [the sample report](example/index.html) locally. [Preview the CSV](example/review.csv) directly on GitHub.

This offline audit reconstructs resolution time from a helpdesk event export. It needs ticket IDs and timestamps, never message bodies.

## Reproduce the seven synthetic cases

    python audit.py events.csv --as-of "2026-07-06 17:00" --target 240
    python -m unittest

Use Python 3.10+ with the standard library. Filter **out/index.html** by ticket or verdict and open **out/review.csv** for the full queue. Copy the outputs before rerunning.

| Verdict | Ticket | What to check |
|---|---|---|
| Breach | T03, T04 | One closed late, one still open. Escalate T04 first. |
| Pending | T05 | Still inside the budget |
| Met | T01, T02, T07 | Weekend, customer wait and reopened case |
| Review | T06 | Resume without an opening event. Recover history before reporting. |

Two breaches out of six auditable tickets is a snapshot. For closed-ticket compliance use three met out of four closed. Mixing denominators changes the story.

## Policy to agree with a client

Export the headers in events.csv. Convert timestamps to India time at minute precision before exporting. Keep identifiers pseudonymous. Events can arrive out of order. An ambiguous same-minute pair or invalid transition sends the entire ticket to review. Events beyond the cutoff are ignored.

- Monday to Friday, 09:00–18:00 IST. Repeat --holiday YYYY-MM-DD for local closures.
- Start with open. Pause on wait, continue on resume. A waiting ticket may close directly.
- close stops the clock. reopen carries previous minutes forward. Exactly at target counts as on time.
- One policy per run. Split queues with different calendars or contracts first.

Missing events that still form a valid sequence cannot be detected. Confirm that wait really means waiting on the customer. Internal handoffs should keep counting.
