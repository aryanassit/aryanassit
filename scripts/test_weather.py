import unittest
from PIL import Image, ImageChops
from render_weather import normalize, select_snapshot, condition, render_frame, FRAMES, OUT
import json

class WeatherTests(unittest.TestCase):
    def sample(self):
        return normalize({"current":{"time":"2027-01-01T19:15","weather_code":2,
            "temperature_2m":13.2,"cloud_cover":65,"wind_speed_10m":10.5,"is_day":0}})

    def test_snapshot(self):
        sample=self.sample()
        self.assertEqual(sample["city"],"Gurugram")
        self.assertEqual(condition(sample["weather_code"]),"Partly cloudy")
        self.assertFalse(sample["is_day"])
        self.assertEqual(sample["temperature_c"],13.2)

    def test_material_weather_change(self):
        old=self.sample()
        new=dict(old, observed_local="2027-01-01T20:15",temperature_c=13.3)
        self.assertEqual(select_snapshot(old,new),old)
        self.assertEqual(select_snapshot(old,dict(new,weather_code=61))["weather_code"],61)
        self.assertEqual(select_snapshot(old,dict(new,observed_local="2027-01-02T01:15")),old)

    def test_actual_visible_motion(self):
        s=self.sample()
        a=render_frame(s,0); b=render_frame(s,FRAMES//2)
        self.assertIsNotNone(ImageChops.difference(a,b).getbbox())
        # Temperature and timestamps must never appear in the visible banner.
        self.assertIsNone(ImageChops.difference(a,render_frame(dict(s,temperature_c=42,observed_local="2027-01-03T12:00"),0)).getbbox())
        self.assertIsNotNone(ImageChops.difference(a,render_frame(dict(s,weather_code=61),0)).getbbox())
        with Image.open(OUT/"weather-banner.gif") as animation:
            self.assertEqual(animation.n_frames,FRAMES)
            self.assertEqual(animation.info["loop"],0)
            animation.seek(0); first=animation.convert("RGB")
            animation.seek(FRAMES//2)
            self.assertIsNotNone(ImageChops.difference(first,animation.convert("RGB")).getbbox())

if __name__=="__main__": unittest.main()
