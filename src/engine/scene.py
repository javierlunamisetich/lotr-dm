from enum import Enum
from typing import List, Optional

class SceneState(Enum):
    SETUP = "SETUP"
    ACTION = "ACTION"
    RESOLUTION = "RESOLUTION"
    FINISHED = "FINISHED"

class Scene:
    def __init__(self, location: str, goal: str = ""):
        self.location = location
        self.goal = goal
        self.npcs: List[str] = []
        self.tone: str = "Neutral"
        self.challenge_level: int = 1
        self.state: SceneState = SceneState.SETUP
        self.clues_revealed: List[str] = []
        self.tension: int = 0 # 0-10 Clock

    def add_npc(self, name: str):
        if name not in self.npcs:
            self.npcs.append(name)

    def next_state(self):
        if self.state == SceneState.SETUP:
            self.state = SceneState.ACTION
        elif self.state == SceneState.ACTION:
            self.state = SceneState.RESOLUTION
        elif self.state == SceneState.RESOLUTION:
            self.state = SceneState.FINISHED

    def to_dict(self):
        return {
            "location": self.location,
            "goal": self.goal,
            "npcs": self.npcs,
            "state": self.state.value,
            "tension": self.tension
        }
