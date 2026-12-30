import datetime as dt
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from update_contributions import (
    CalendarParser, dates_for, metrics, validate, render, fingerprint, publish
)


class ContributionTests(unittest.TestCase):
    end = dt.date(2026, 12, 30)

    def fixture(self):
        dates = dates_for(self.end)
        days = dict.fromkeys(dates, 0)
        days[dates[-1]] = 3
        days[dates[-2]] = 2
        days[dates[-3]] = 1
        days[dates[-32]] = 7
        return days

    def test_metrics(self):
        self.assertEqual(metrics(self.fixture()), (13, 4, 6, 3))

    def test_partial_input_rejected(self):
        days = self.fixture()
        days.pop(self.end)
        with self.assertRaises(ValueError):
            validate(days, self.end)

    def test_parser_preserves_zero_and_numeric_counts(self):
        parser = CalendarParser()
        parser.feed('<td id="contribution-day-component-0-0" data-date="2026-12-27"></td>'
                    '<tool-tip for="contribution-day-component-0-0">No contributions on December 27th.</tool-tip>'
                    '<td id="contribution-day-component-1-0" data-date="2026-12-28"></td>'
                    '<tool-tip for="contribution-day-component-1-0">1,234 contributions on December 28th.</tool-tip>')
        self.assertEqual(parser.counts(), {dt.date(2026,12,27): 0, dt.date(2026,12,28): 1234})

    def test_svg_contains_data_and_accessible_labels(self):
        result = render(self.fixture())
        parsed = ET.fromstring(result)
        self.assertEqual(parsed.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertIn("13 contributions over 365 days", result)
        self.assertIn("2026-12-30: 3 contributions", result)
        self.assertIn("prefers-reduced-motion", result)

    def test_no_timestamp_only_update(self):
        days = self.fixture()
        new_end = self.end + dt.timedelta(days=1)
        changed = dict.fromkeys(dates_for(new_end), 0)
        changed.update({day: count for day, count in days.items() if day in changed})
        self.assertEqual(fingerprint(days), fingerprint(changed))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"contributions.svg"
            self.assertTrue(publish(days, path))
            self.assertFalse(publish(changed, path))
            changed[new_end] = 4
            self.assertTrue(publish(changed, path))


if __name__ == "__main__":
    unittest.main()
