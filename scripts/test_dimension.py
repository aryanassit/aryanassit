import datetime as dt
import re
import unittest
import xml.etree.ElementTree as ET

from render_profile import THEMES, ROOT, read_days, svg, txt
from render_dimension import dimension_header, landscape, prism

NS={"s":"http://www.w3.org/2000/svg"}

class DimensionalTests(unittest.TestCase):
    def setUp(self):
        self.days=read_days(ROOT/"assets"/"contributions.svg")

    def test_day_counts_exact_and_complete(self):
        for theme in THEMES.values():
            image=landscape(self.days,theme,svg,txt)
            root=ET.fromstring(image)
            records={}
            for group in root.findall(".//s:g",NS):
                label=group.find("s:title",NS)
                if label is not None:
                    match=re.fullmatch(r"(\d{4}-\d{2}-\d{2}): (\d+) contributions",label.text)
                    if match:
                        date=dt.date.fromisoformat(match[1])
                        self.assertNotIn(date,records)
                        records[date]=int(match[2])
            self.assertEqual(records,self.days)
            self.assertIn(f"last 14 days: {sum(list(self.days.values())[-14:])}",image)
            self.assertIn(f"last 7 days: {sum(list(self.days.values())[-7:])}",image)

    def test_prism_has_three_faces(self):
        content="<svg>"+prism(10,20,12,7,30,"#ffffff","#888888","#111111")+"</svg>"
        self.assertEqual(len(ET.fromstring(content)),3)

    def test_deterministic_local_and_reduced_motion(self):
        for t in THEMES.values():
            for val in (dimension_header(t,svg,txt),landscape(self.days,t,svg,txt)):
                ET.fromstring(val)
                self.assertNotIn("<script",val)
                self.assertNotIn("https://",val)
                self.assertIn("prefers-reduced-motion:reduce",val)
            self.assertEqual(landscape(self.days,t,svg,txt),landscape(self.days,t,svg,txt))

if __name__=="__main__":
    unittest.main()
