import unittest
import xml.etree.ElementTree as ET
from render_profile import THEMES, svg, txt
from render_identity import generate, GROUPS, PROJECTS, LINKS

class IdentityTests(unittest.TestCase):
    def test_artwork(self):
        for theme in THEMES.values():
            cards=generate(theme,svg,txt)
            self.assertEqual(len(cards),2+len(PROJECTS)+len(LINKS))
            for name,content in cards.items():
                root=ET.fromstring(content)
                self.assertNotIn("<script",content)
                self.assertIsNotNone(root.attrib.get("aria-labelledby"))
                self.assertIn("viewBox",root.attrib)
            for _,_,marks,_ in GROUPS:
                for _,name in marks:
                    self.assertIn(name,cards["atlas"])

    def test_views_use_unique_ids(self):
        for t in THEMES.values():
            root=ET.fromstring(generate(t,svg,txt)["atlas"])
            ids=[i.attrib["id"] for i in root.iter() if "id" in i.attrib]
            self.assertEqual(len(ids),len(set(ids)))

if __name__=="__main__": unittest.main()
