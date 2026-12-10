import unittest
from funnel_metrics import summarize


def event(stage, at='2026-01-01T00:00:00Z', case='case-1'):
    return {'case_id': case, 'stage': stage, 'at': at}


class FunnelTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(summarize([])['cases'], 0)
        self.assertIsNone(summarize([])['conversion_from_applied']['hired'])

    def test_full_path(self):
        stages = ['applied', 'screened', 'interviewed', 'offered', 'hired']
        result = summarize([event(s, f'2026-01-0{i+1}T00:00:00Z') for i, s in enumerate(stages)])
        self.assertEqual(result['current']['hired'], 1)
        self.assertEqual(result['median_hours_from_applied']['hired'], 96)

    def test_out_of_order(self):
        result = summarize([event('screened', '2026-01-02T00:00:00Z'), event('applied')])
        self.assertEqual(result['reached']['screened'], 1)

    def test_cohort_conversion(self):
        result = summarize([event('applied'), event('applied', case='case-2'), event('screened', '2026-01-02T00:00:00Z')])
        self.assertEqual(result['conversion_from_applied']['screened'], .5)
        self.assertEqual(sum(result['current'].values()), 2)

    def test_median(self):
        rows = [event('applied'), event('screened', '2026-01-02T00:00:00Z'), event('applied', case='case-2'), event('screened', '2026-01-04T00:00:00Z', 'case-2')]
        self.assertEqual(summarize(rows)['median_hours_from_applied']['screened'], 48)

    def test_terminal(self):
        result = summarize([event('applied'), event('withdrawn', '2026-01-02T00:00:00Z')])
        self.assertEqual(result['current']['withdrawn'], 1)

    def test_after_terminal(self):
        with self.assertRaises(ValueError):
            summarize([event('applied'), event('closed', '2026-01-02T00:00:00Z'), event('screened', '2026-01-03T00:00:00Z')])

    def test_skip(self):
        with self.assertRaises(ValueError):
            summarize([event('applied'), event('interviewed', '2026-01-02T00:00:00Z')])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            summarize([event('applied'), event('applied')])

    def test_equal_instant(self):
        with self.assertRaises(ValueError):
            summarize([event('applied'), event('screened', '2025-12-31T19:00:00-05:00')])

    def test_timezone(self):
        result = summarize([event('applied'), event('screened', '2026-01-01T20:00:00-05:00')])
        self.assertEqual(result['median_hours_from_applied']['screened'], 25)

    def test_naive(self):
        with self.assertRaises(ValueError):
            summarize([event('applied', '2026-01-01T00:00:00')])

    def test_missing_start(self):
        with self.assertRaises(ValueError):
            summarize([event('screened')])

    def test_unknown_stage(self):
        with self.assertRaises(ValueError):
            summarize([event('unknown')])

    def test_bad_id(self):
        with self.assertRaises(ValueError):
            summarize([event('applied', case='real-name')])

    def test_extra_data(self):
        with self.assertRaises(ValueError):
            summarize([dict(event('applied'), extra='not permitted')])

    def test_no_ids_in_output(self):
        self.assertNotIn('case-1', str(summarize([event('applied')])))
