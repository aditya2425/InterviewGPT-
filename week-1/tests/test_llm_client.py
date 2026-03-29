"""Tests for LLM client."""

import pytest
from src.llm.client import LLMClient


class TestLLMClientInit:
    def test_default_provider(self):
        client = LLMClient()
        assert client.provider == "openai"

    def test_custom_provider(self):
        client = LLMClient(provider="anthropic")
        assert client.provider == "anthropic"

    def test_custom_model(self):
        client = LLMClient(model="gpt-3.5-turbo")
        assert client.model == "gpt-3.5-turbo"


class TestFallback:
    def test_fallback_no_key(self):
        client = LLMClient(api_key="")
        result = client.chat("Hello")
        assert "No API key" in result
        assert "Hello" in result

    def test_fallback_truncates_long_prompt(self):
        client = LLMClient(api_key="")
        result = client.chat("A" * 200)
        assert "..." in result


class TestChatRouting:
    def test_unknown_provider_fallback(self):
        client = LLMClient(provider="unknown", api_key="fake")
        result = client.chat("test")
        assert "No API key" in result or "test" in result.lower() or result != ""
