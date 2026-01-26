from dataclasses import dataclass, field
from typing import List, Dict
import datetime

@dataclass
class JournalEntry:
    timestamp: str
    type: str # NARRATIVE, ROLL, QUEST, SYSTEM
    content: str

class Journal:
    def __init__(self):
        self.entries: List[JournalEntry] = []

    def add_entry(self, type: str, content: str):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.entries.append(JournalEntry(timestamp, type, content))

    def to_dict(self) -> List[Dict]:
        return [entry.__dict__ for entry in self.entries]

    @classmethod
    def from_dict(cls, data: List[Dict]):
        journal = cls()
        for item in data:
            journal.entries.append(JournalEntry(**item))
        return journal
