import json
from src.ai.gemini import DungeonMaster
from src.engine.actions import Action, ActionCheck, ActionSocial, ActionCombat, ActionTravel

class IntentionParser:
    def __init__(self, dm: DungeonMaster):
        self.dm = dm

    def parse(self, user_input: str, scene_context: dict) -> dict:
        """
        Uses the AI to parse user input into a structured intention.
        Returns a dict representing the action.
        """
        prompt = f"""
        Analyze the player's input in the context of the current scene.
        Scene: {json.dumps(scene_context)}
        Player Input: "{user_input}"

        Classify the intention into one of these categories:
        1. CHECK: Skill check (Explore, Athletics, Stealth, etc.)
        2. SOCIAL: Interaction with NPC (Persuade, Intimidate, etc.)
        3. COMBAT: Attack or combat maneuver
        4. TRAVEL: Journey related
        5. NARRATIVE: Pure roleplay, no dice needed.

        Output ONLY valid JSON:
        {{
            "type": "CHECK" | "SOCIAL" | "COMBAT" | "TRAVEL" | "NARRATIVE",
            "skill": "Skill Name" (for CHECK),
            "attribute": "strength"|"heart"|"wits" (inferred for CHECK),
            "target": "Target Name" (for SOCIAL/COMBAT),
            "reasoning": "Brief explanation"
        }}
        """
        
        try:
            # Access model via provider for direct generation (not chat)
            from src.ai.provider import GeminiProvider
            if isinstance(self.dm.provider, GeminiProvider):
                response = self.dm.provider.model.generate_content(prompt)
                text = response.text.strip()
            else:
                # Fallback for other providers
                text = '{"type": "NARRATIVE", "reasoning": "Provider does not support direct generation"}'
            # Clean markdown code blocks if present
            if text.startswith("```json"):
                text = text[7:-3]
            elif text.startswith("```"):
                text = text[3:-3]
            
            return json.loads(text)
        except Exception as e:
            print(f"Error parsing intention: {e}")
            return {"type": "NARRATIVE", "reasoning": "Fallback due to error"}
