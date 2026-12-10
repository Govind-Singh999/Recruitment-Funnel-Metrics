"""Aggregate synthetic recruitment workflow events; no candidate scoring."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from statistics import median

STAGES = ('applied', 'screened', 'interviewed', 'offered', 'hired')
TERMINAL = ('withdrawn', 'closed')
IDENTIFIER = re.compile(r'case-[0-9]{1,12}', re.ASCII)


def timestamp(value):
    if not isinstance(value, str) or len(value) > 64:
        raise ValueError('invalid timestamp')
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError('timezone required')
    return dt.astimezone(timezone.utc)


def summarize(events):
    if not isinstance(events, list) or len(events) > 50000:
        raise ValueError('expected bounded event list')
    groups = defaultdict(list)
    for event in events:
        if not isinstance(event, dict) or set(event) != {'case_id', 'stage', 'at'}:
            raise ValueError('unexpected event fields')
        ident, stage = event['case_id'], event['stage']
        if not isinstance(ident, str) or not IDENTIFIER.fullmatch(ident):
            raise ValueError('synthetic case ID required')
        if stage not in STAGES + TERMINAL:
            raise ValueError('unknown stage')
        groups[ident].append((timestamp(event['at']), stage))
    reached, current = Counter(), Counter()
    elapsed = defaultdict(list)
    for history in groups.values():
        history.sort()
        if history[0][1] != 'applied':
            raise ValueError('first event must be applied')
        start, previous = history[0]
        reached[previous] += 1
        for (prior_time, _), (at, stage) in zip(history, history[1:]):
            if at <= prior_time or previous in TERMINAL + ('hired',):
                raise ValueError('ambiguous timestamp or event after terminal')
            if stage not in TERMINAL and STAGES.index(stage) != STAGES.index(previous) + 1:
                raise ValueError('invalid stage transition')
            reached[stage] += 1
            elapsed[stage].append((at - start).total_seconds() / 3600)
            previous = stage
        current[previous] += 1
    count = len(groups)
    return {'cases': count,
            'reached': {s: reached[s] for s in STAGES + TERMINAL},
            'current': {s: current[s] for s in STAGES + TERMINAL},
            'conversion_from_applied': {s: reached[s] / count if count else None for s in STAGES},
            'median_hours_from_applied': {s: median(elapsed[s]) if elapsed[s] else None for s in STAGES[1:]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    try:
        if not args.input.is_file():
            raise ValueError('regular file required')
        with args.input.open('rb') as handle:
            data = handle.read(4_000_001)
        if len(data) > 4_000_000:
            raise ValueError('input too large')
        print(json.dumps(summarize(json.loads(data)), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        parser.exit(2, f'Invalid input: {type(exc).__name__}\n')


if __name__ == '__main__':
    main()
