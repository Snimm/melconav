import unittest
from vlm_guide import GobotSimulator, VLMWrapper, BlindGuide

class MockTTS:
    def speak(self, text):
        pass

class TestBlindGuide(unittest.TestCase):
    def setUp(self):
        self.sim = GobotSimulator()
        self.vlm = VLMWrapper()
        self.tts = MockTTS()
        self.guide = BlindGuide(self.sim, self.vlm, self.tts)

    def test_where_am_i(self):
        query = "Where am I?"
        response = self.guide.handle_query(query)
        self.assertIn("Living Room", response)

    def test_navigation_valid(self):
        query = "How do I go to the bathroom?"
        response = self.guide.handle_query(query)
        # Check for key navigation terms
        self.assertTrue("living room" in response.lower())
        self.assertTrue("hallway" in response.lower())
        self.assertTrue("bathroom" in response.lower())

    def test_navigation_invalid(self):
        query = "How do I go to the moon?"
        response = self.guide.handle_query(query)
        # Check for failure indication
        self.assertTrue("could not find path" in response.lower() or "not found" in response.lower())

    def test_description(self):
        query = "Describe what you see."
        response = self.guide.handle_query(query)
        self.assertTrue("room" in response.lower() or "living room" in response.lower())

if __name__ == '__main__':
    unittest.main()
