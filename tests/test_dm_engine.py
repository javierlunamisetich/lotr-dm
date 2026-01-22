import unittest
from unittest.mock import MagicMock, patch
from src.dm_engine import DungeonMaster

class TestDungeonMaster(unittest.TestCase):
    @patch('src.dm_engine.genai')
    def test_initialization(self, mock_genai):
        dm = DungeonMaster(api_key="fake_key")
        mock_genai.configure.assert_called_with(api_key="fake_key")
        mock_genai.GenerativeModel.assert_called_with("gemini-1.5-flash")

    @patch('src.dm_engine.genai')
    def test_start_game_with_context(self, mock_genai):
        dm = DungeonMaster(api_key="fake_key")
        dm.load_context("Rulebook Content")
        
        mock_chat = MagicMock()
        dm.model.start_chat.return_value = mock_chat
        
        dm.start_game()
        
        # Verify start_chat was called with history containing context
        call_args = dm.model.start_chat.call_args
        history = call_args.kwargs['history']
        self.assertTrue(len(history) >= 2)
        self.assertIn("Rulebook Content", history[0]['parts'][0])

    @patch('src.dm_engine.genai')
    def test_send_message(self, mock_genai):
        dm = DungeonMaster(api_key="fake_key")
        mock_chat = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "DM Response"
        mock_chat.send_message.return_value = mock_response
        dm.chat = mock_chat
        
        response = dm.send_message("I attack!")
        
        self.assertEqual(response, "DM Response")
        mock_chat.send_message.assert_called_with("I attack!")

if __name__ == '__main__':
    unittest.main()
