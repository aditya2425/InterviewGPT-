"""Multi-provider LLM client."""

from __future__ import annotations

from src.config.settings import (
    OPENAI_API_KEY, ANTHROPIC_API_KEY,
    DEFAULT_LLM_PROVIDER, OPENAI_CHAT_MODEL, ANTHROPIC_CHAT_MODEL,
)


class LLMClient:
    """Unified LLM client supporting OpenAI and Anthropic."""

    def __init__(
        self,
        provider: str = "",
        model: str = "",
        api_key: str = "",
    ):
        self.provider = provider or DEFAULT_LLM_PROVIDER
        if self.provider == "openai":
            self.model = model or OPENAI_CHAT_MODEL
            self.api_key = api_key or OPENAI_API_KEY
        else:
            self.model = model or ANTHROPIC_CHAT_MODEL
            self.api_key = api_key or ANTHROPIC_API_KEY

    def chat(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.7,
    ) -> str:
        """Send a chat message and return the response."""
        if not self.api_key:
            return self._fallback(prompt)

        if self.provider == "openai":
            return self._call_openai(prompt, system, temperature)
        elif self.provider == "anthropic":
            return self._call_anthropic(prompt, system, temperature)
        return self._fallback(prompt)

    def _call_openai(self, prompt: str, system: str, temperature: float) -> str:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            response = client.chat.completions.create(
                model=self.model, messages=messages, temperature=temperature,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            return f"Error: {e}"

    def _call_anthropic(self, prompt: str, system: str, temperature: float) -> str:
        try:
            from anthropic import Anthropic
            client = Anthropic(api_key=self.api_key)
            response = client.messages.create(
                model=self.model,
                max_tokens=2048,
                system=system or "You are a helpful assistant.",
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
            return response.content[0].text
        except Exception as e:
            return f"Error: {e}"

    def _fallback(self, prompt: str) -> str:
        """Fallback when no API key is available."""
        return f"[No API key configured for {self.provider}] Prompt: {prompt[:100]}..."
