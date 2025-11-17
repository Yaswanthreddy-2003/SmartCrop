import unittest
from pathlib import Path
from PIL import Image

from advisory.utils import pest_detection
from advisory.utils import weather as weather_utils
from advisory.ai_engine import llm_advisor


class UtilsTests(unittest.TestCase):
    def test_weather_placeholder(self):
        data = weather_utils.get_weather_for_city('Nowhere')
        self.assertIsInstance(data, dict)
        self.assertIn('temp', data)
        self.assertIn('humidity', data)
        self.assertIn('rain', data)

    def test_llm_advisor_explain(self):
        resp = llm_advisor.explain_pest_issue('Leaf Spot')
        self.assertIsInstance(resp, str)
        self.assertGreater(len(resp), 0)

    def test_pest_detection_with_dummy_image(self):
        tmp = Path('advisory/tests/tmp')
        tmp.mkdir(parents=True, exist_ok=True)
        p = tmp / 'leaf.png'
        img = Image.new('RGB', (160, 160), color=(34, 139, 34))
        img.save(p)
        pred = pest_detection.predict_from_image(str(p))
        self.assertIn(pred, ['Healthy', 'Leaf Spot', 'Blight'])


if __name__ == '__main__':
    unittest.main()
