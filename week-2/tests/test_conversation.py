"""Tests for conversation manager."""

import pytest
from src.session.conversation import Message, MessageRole, ConversationManager


class TestMessage:
    def test_defaults(self):
        msg = Message()
        assert msg.role == MessageRole.SYSTEM
        assert msg.content == ""
        assert msg.turn_number == 0
        assert msg.is_follow_up is False

    def test_to_dict(self):
        msg = Message(role=MessageRole.INTERVIEWER, content="Q1?", turn_number=1)
        d = msg.to_dict()
        assert d["role"] == "interviewer"
        assert d["content"] == "Q1?"
        assert d["turn_number"] == 1

    def test_from_dict(self):
        msg = Message.from_dict({"role": "candidate", "content": "My answer", "turn_number": 2})
        assert msg.role == MessageRole.CANDIDATE
        assert msg.content == "My answer"

    def test_roundtrip(self):
        msg = Message(role=MessageRole.INTERVIEWER, content="Q?", turn_number=1, is_follow_up=True)
        restored = Message.from_dict(msg.to_dict())
        assert restored.role == msg.role
        assert restored.content == msg.content
        assert restored.is_follow_up is True


class TestMessageRole:
    def test_values(self):
        assert MessageRole.INTERVIEWER.value == "interviewer"
        assert MessageRole.CANDIDATE.value == "candidate"
        assert MessageRole.SYSTEM.value == "system"


class TestConversationManager:
    def test_empty(self):
        cm = ConversationManager()
        assert cm.message_count() == 0
        assert cm.get_history() == []

    def test_add_system_message(self):
        cm = ConversationManager()
        msg = cm.add_system_message("Welcome to the interview.")
        assert msg.role == MessageRole.SYSTEM
        assert cm.message_count() == 1

    def test_add_question(self):
        cm = ConversationManager()
        msg = cm.add_question("What is Python?", turn_number=1)
        assert msg.role == MessageRole.INTERVIEWER
        assert msg.turn_number == 1

    def test_add_answer(self):
        cm = ConversationManager()
        msg = cm.add_answer("Python is a language.", turn_number=1)
        assert msg.role == MessageRole.CANDIDATE

    def test_add_follow_up(self):
        cm = ConversationManager()
        msg = cm.add_question("Can you elaborate?", turn_number=1, is_follow_up=True)
        assert msg.is_follow_up is True

    def test_get_history_is_copy(self):
        cm = ConversationManager()
        cm.add_system_message("Hello")
        history = cm.get_history()
        history.clear()
        assert cm.message_count() == 1

    def test_get_turn_messages(self):
        cm = ConversationManager()
        cm.add_question("Q1?", turn_number=1)
        cm.add_answer("A1.", turn_number=1)
        cm.add_question("Q2?", turn_number=2)
        turn1 = cm.get_turn_messages(1)
        assert len(turn1) == 2

    def test_clear(self):
        cm = ConversationManager()
        cm.add_system_message("Hello")
        cm.add_question("Q?", turn_number=1)
        cm.clear()
        assert cm.message_count() == 0


class TestFormatTranscript:
    def test_basic_transcript(self):
        cm = ConversationManager()
        cm.add_system_message("Interview starting.")
        cm.add_question("What is Python?", turn_number=1)
        cm.add_answer("Python is a language.", turn_number=1)
        transcript = cm.format_transcript()
        assert "[System]" in transcript
        assert "[Interviewer]" in transcript
        assert "[Candidate]" in transcript
        assert "What is Python?" in transcript

    def test_follow_up_marked(self):
        cm = ConversationManager()
        cm.add_question("Follow up?", turn_number=1, is_follow_up=True)
        transcript = cm.format_transcript()
        assert "(follow-up)" in transcript

    def test_empty_transcript(self):
        cm = ConversationManager()
        assert cm.format_transcript() == ""


class TestConversationSerialization:
    def test_to_dict(self):
        cm = ConversationManager()
        cm.add_question("Q?", turn_number=1)
        cm.add_answer("A.", turn_number=1)
        d = cm.to_dict()
        assert len(d["messages"]) == 2

    def test_from_dict(self):
        data = {
            "messages": [
                {"role": "interviewer", "content": "Q?", "turn_number": 1},
                {"role": "candidate", "content": "A.", "turn_number": 1},
            ]
        }
        cm = ConversationManager.from_dict(data)
        assert cm.message_count() == 2
        assert cm.messages[0].role == MessageRole.INTERVIEWER

    def test_roundtrip(self):
        cm = ConversationManager()
        cm.add_system_message("Welcome")
        cm.add_question("Q1?", turn_number=1)
        cm.add_answer("A1.", turn_number=1)
        restored = ConversationManager.from_dict(cm.to_dict())
        assert restored.message_count() == 3
        assert restored.messages[2].content == "A1."
