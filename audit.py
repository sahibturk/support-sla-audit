"""Rebuild resolution clocks from ticket events in Indian local time."""
import argparse
import csv
from collections import defaultdict
from datetime import datetime, timedelta, date


def minutes(start, end, holidays):
    total = 0
    day = start.replace(hour=9, minute=0)
    while day < end:
        if day.weekday() < 5 and day.date() not in holidays:
            span = min(end, day + timedelta(hours=9)) - max(start, day)
            total += max(0, int(span.total_seconds() // 60))
        day += timedelta(days=1)
    return total


def audit(events, cutoff, holidays, target):
    if target <= 0:
        raise ValueError('Target must be positive')
    tickets = defaultdict(list)
    for row in events:
        stamp = datetime.strptime(row['time'], '%Y-%m-%d %H:%M')
        if not row['ticket'].strip():
            raise ValueError('Blank ticket')
        if stamp <= cutoff:
            tickets[row['ticket']].append((stamp, row['event']))
    allowed = {None: {'open'}, 'open': {'wait', 'close'},
               'wait': {'resume', 'close'}, 'resume': {'wait', 'close'}, 'close': {'reopen'},
               'reopen': {'wait', 'close'}}
    results = []
    for ticket, history in sorted(tickets.items()):
        state = previous = None
        active = paused = 0
        for stamp, event in sorted(history):
            if stamp == previous or event not in allowed[state]:
                results.append(('Review', ticket, 'Invalid sequence', '', '', ''))
                break
            if previous:
                duration = minutes(previous, stamp, holidays)
                if state == 'wait':
                    paused += duration
                elif state != 'close':
                    active += duration
            previous, state = stamp, event
        else:
            tail = minutes(previous, cutoff, holidays)
            if state == 'wait':
                paused += tail
            elif state != 'close':
                active += tail
            status = 'Breach' if active > target else ('Met' if state == 'close' else 'Pending')
            results.append((status, ticket, state, active, paused, max(0, active - target)))
    return results


if __name__ == '__main__':
    from report import publish
    p = argparse.ArgumentParser()
    p.add_argument('events')
    p.add_argument('--as-of', required=True)
    p.add_argument('--holiday', type=date.fromisoformat, action='append', default=[])
    p.add_argument('--target', type=int, default=240)
    a = p.parse_args()
    with open(a.events, encoding='utf-8-sig', newline='') as f:
        rows = audit(csv.DictReader(f), datetime.strptime(a.as_of, '%Y-%m-%d %H:%M'),
                     set(a.holiday), a.target)
    publish('Resolution clock audit', f'{a.as_of} IST / {a.target} min / holidays {", ".join(map(str, a.holiday)) or "none"}',
            ['Verdict', 'Ticket', 'Last event', 'Active min', 'Paused min', 'Over min'], rows,
            [(key, sum(r[0] == key for r in rows)) for key in ('Breach', 'Pending', 'Met', 'Review')])
