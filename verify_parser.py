import json
import unittest
from nba_props_scraper import parse_nba_props

class TestNBAParser(unittest.TestCase):
    def setUp(self):
        # Load the mock data
        with open('mock_prizepicks_data.json', 'r') as f:
            self.mock_data = json.load(f)

    def test_parse_nba_props(self):
        props = parse_nba_props(self.mock_data)

        # Check that we got exactly one prop (the NBA one)
        self.assertEqual(len(props), 1)

        prop = props[0]

        # Check details
        self.assertEqual(prop['player_name'], "LeBron James")
        self.assertEqual(prop['team'], "LAL")
        self.assertEqual(prop['description'], "Points")
        self.assertEqual(prop['line_score'], 25.5)
        self.assertEqual(prop['projection_id'], "1")

        # Ensure the NHL one was skipped
        for p in props:
            self.assertNotEqual(p['description'], "Goals")

if __name__ == '__main__':
    unittest.main()
