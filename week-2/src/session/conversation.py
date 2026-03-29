"""Conversation flow management for interviews."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class MessageRole(str, Enum):
    INTERVIEWER = "interviewer"
    CANDIDATE = "candidate"
    SYSTEM = "system"


@dataclass
class Message:
    """A single message in the conversation."""
    role: MessageRole = MessageRole.SYSTEM
    content: str = ""
    turn_number: int = 0
    is_follow_up: bool = False
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "role": self.role.value,
            "content": self.content,
            "turn_number": self.turn_number,
            "is_follow_up": self.is_follow_up,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Message:
        return cls(
            role=MessageRole(data.get("role", "system")),
            content=data.get("content", ""),
            turn_number=data.get("turn_number", 0),
            is_follow_up=data.get("is_follow_up", False),
            metadata=data.get("metadata", {}),
        )


class ConversationManager:
    """Manage the conversation flow of an interview."""

    def __init__(self):
        self.messages: list[Message] = []

    def add_system_message(self, content: str) -> Message:
        msg = Message(role=MessageRole.SYSTEM, content=content)
        self.messages.append(msg)
        return msg

    def add_question(self, question_text: str, turn_number: int,
                     is_follow_up: bool = False) -> Message:
        msg = Message(
            role=MessageRole.INTERVIEWER,
            content=question_text,
            turn_number=turn_number,
            is_follow_up=is_follow_up,
        )
        self.messages.append(msg)
        return msg

    def add_answer(self, answer_text: str, turn_number: int,
                   is_follow_up: bool = False) -> Message:
        msg = Message(
            role=MessageRole.CANDIDATE,
            content=answer_text,
            turn_number=turn_number,
            is_follow_up=is_follow_up,
        )
        self.messages.append(msg)
        return msg

    def get_history(self) -> list[Message]:
        return self.messages[:]

    def get_turn_messages(self, turn_number: int) -> list[Message]:
        return [m for m in self.messages if m.turn_number == turn_number]

    def message_count(self) -> int:
        return len(self.messages)

    def clear(self) -> None:
        self.messages.clear()

    def format_transcript(self) -> str:
        """Format the conversation as a readable transcript."""
        lines = []
        for msg in self.messages:
            prefix = {
                MessageRole.INTERVIEWER: "Interviewer",
                MessageRole.CANDIDATE: "Candidate",
                MessageRole.SYSTEM: "System",
            }[msg.role]

            follow_up = " (follow-up)" if msg.is_follow_up else ""
            lines.append(f"[{prefix}{follow_up}] {msg.content}")

        return "\n\n".join(lines)

    def to_dict(self) -> dict:
        return {"messages": [m.to_dict() for m in self.messages]}

    @classmethod
    def from_dict(cls, data: dict) -> ConversationManager:
        mgr = cls()
        mgr.messages = [Message.from_dict(m) for m in data.get("messages", [])]
        return mgr
