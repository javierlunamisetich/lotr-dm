import unittest
from unittest.mock import patch
from src.dice import roll_feat_die, roll_success_die, roll_pool

class TestDice(unittest.TestCase):
    @patch('random.randint')
    def test_feat_die_eye(self, mock_rand):
        mock_rand.return_value = 11
        val, sym = roll_feat_die()
        self.assertEqual(val, 0)
        self.assertIn("👁️", sym)

    @patch('random.randint')
    def test_feat_die_gandalf(self, mock_rand):
        mock_rand.return_value = 12
        val, sym = roll_feat_die()
        self.assertEqual(val, 12)
        self.assertIn("ᚠ", sym)

    @patch('random.randint')
    def test_success_die_weary(self, mock_rand):
        mock_rand.return_value = 3
        
        # Not weary
        val, sym = roll_success_die(weary=False)
        self.assertEqual(val, 3)
        
        # Weary
        val, sym = roll_success_die(weary=True)
        self.assertEqual(val, 0)
        self.assertIn("strike", sym)

    @patch('random.randint')
    def test_roll_pool(self, mock_rand):
        # Mock sequence: Feat(5), Success(6), Success(4)
        mock_rand.side_effect = [5, 6, 4]
        
        result = roll_pool(success_dice=2)
        
        self.assertEqual(result['feat_die'], "5")
        self.assertEqual(result['total'], 5 + 6 + 4)
        self.assertEqual(result['tengwars'], 1)

if __name__ == '__main__':
    unittest.main()
