import datetime as dt
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from render_profile import calendar, header, metrics, primary_mix, read_days, stack, stats, THEMES, ROOT

class ProfileTests(unittest.TestCase):
    def test_calendar_source(self):
        days=read_days(ROOT/'assets'/'contributions.svg')
        self.assertEqual(len(days),365)
        self.assertEqual(sum(days.values()),metrics(days)[0])

    def test_current_streak_allows_unfinished_day(self):
        base=dt.date(2026,1,1)
        data={base+dt.timedelta(days=i):n for i,n in enumerate([1,1,0,1,1,1,0])}
        self.assertEqual(metrics(data),(5,5,5,3,3))
        data[base+dt.timedelta(days=7)]=0
        self.assertEqual(metrics(data)[3],0)

    def test_metadata_mix(self):
        self.assertEqual(sum(primary_mix(ROOT/'assets'/'project-activity.svg').values()),4)

    def test_svg_cards(self):
        days=read_days(ROOT/'assets'/'contributions.svg')
        for theme in THEMES.values():
            for content in (header(theme),stack(theme),calendar(days,theme),
                            stats(days,{'basis':'bytes','values':{'Python':12,'JavaScript':18}},theme)):
                root=ET.fromstring(content)
                self.assertEqual(root.attrib['width'],'960')
                self.assertNotIn('<script',content)
                self.assertNotIn('https://',content)

if __name__=='__main__':
    unittest.main()
