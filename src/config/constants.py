from enum import Enum

class GameState(Enum):
    LOBBY = "lobby"
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"
    CANCELLED = "cancelled"

class ButtonEmoji:
    A = "🇦"
    B = "🇧"
    C = "🇨"
    D = "🇩"
    JOIN = "✅"
    LEAVE = "❌"

COLORS = {
    "lobby": 0x3498db,      # Bleu
    "question": 0xf39c12,   # Orange
    "correct": 0x2ecc71,    # Vert
    "eliminated": 0xe74c3c, # Rouge
    "winner": 0xf1c40f      # Or
}
