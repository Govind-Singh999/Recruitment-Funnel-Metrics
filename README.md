# Recruitment Funnel Metrics | HRTech Analytics

GOVIND AI LABS — Govind Singh Kushwah. Independent AI-assisted Python utility for offline aggregate recruitment workflow analysis. Python 3.10+, standard library only.

## Run

```sh
python funnel_metrics.py examples/events.json
python -m unittest discover -s tests -v
```

The fictional example contains two cases: one reaches interview and one withdraws. The screened and interviewed conversion from applied is 50%; median elapsed times for those stages are 24 and 48 hours respectively. The unit suite has 17 tests. See TEST_REPORT.txt and examples/results.json.

## Scope

Inputs must use synthetic case identifiers and timezone-aware timestamps. The tool sorts events by time, requires sequential stages, refuses repeated/equal-time or post-terminal events, and outputs counts, conversion from applied and medians. No scoring, ranking, outreach, personal-data collection, live ATS access or LLM is implemented. Synthetic ID validation is not a privacy or anonymization guarantee. Not a production HR analytics system. Skipped/reopened stages are not supported.

## Attribution

Research context: OpenCATS (https://github.com/opencats/OpenCATS), OpenATS (https://github.com/academy-ux/openats), Applicant Tracking System (https://github.com/techrivers/Applicant-Tracking-System). These projects inspired the choice of problem domain only. No upstream source, data or assets copied or bundled. Their respective licenses remain unchanged. The original contribution is released under MIT, subject to ownership rights in that contribution.

Maintained by GOVIND AI LABS (Govind Singh Kushwah), with AI-assisted development.


## Discoverability

Calculate aggregate recruitment funnel conversions, stage counts and median time-to-stage from synthetic event logs, with strict transition and timezone validation.

Topics: hrtech, recruitment-analytics, python, talent-acquisition, recruitment-metrics, funnel-analysis, staffing, govind-ai-labs, open-source.
