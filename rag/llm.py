"""Chat model client: gpt-5.4-mini in Microsoft Foundry, through the OpenAI v1 API."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Protocol

# Reasoning tokens count against this cap, so it is set well above a short answer's length.
MAX_COMPLETION_TOKENS = 2000
REASONING_EFFORT = "low"


class ContentFiltered(Exception):
    """Azure's content filter blocked the prompt or the completion."""


class ModelError(Exception):
    """The model returned no usable answer (empty, or cut off at the token cap)."""


@dataclass
class ChatResult:
    text: str
    model: str
    usage: dict = field(default_factory=dict)  # prompt, completion and reasoning tokens


class ChatModel(Protocol):
    def complete(self, messages: list[dict]) -> ChatResult: ...


class AzureChat:
    def __init__(
        self, deployment: str | None = None, reasoning_effort: str = REASONING_EFFORT, max_retries: int = 2
    ) -> None:
        from dotenv import load_dotenv
        from openai import OpenAI

        load_dotenv()
        endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "").rstrip("/")
        key = os.environ.get("AZURE_OPENAI_API_KEY", "")
        self.deployment = deployment or os.environ.get("AZURE_OPENAI_CHAT_DEPLOYMENT", "")
        if not endpoint or not key or not self.deployment:
            raise RuntimeError(
                "Answering needs AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY and "
                "AZURE_OPENAI_CHAT_DEPLOYMENT in .env (see .env.example)."
            )
        self.reasoning_effort = reasoning_effort
        # The client retries 429s and honours retry-after; the evaluation raises max_retries.
        self._client = OpenAI(base_url=f"{endpoint}/openai/v1/", api_key=key, max_retries=max_retries)

    def complete(self, messages: list[dict]) -> ChatResult:
        import openai

        try:
            response = self._client.chat.completions.create(
                model=self.deployment,
                messages=messages,
                reasoning_effort=self.reasoning_effort,
                max_completion_tokens=MAX_COMPLETION_TOKENS,
            )
        except openai.BadRequestError as error:
            # Azure rejects a filtered prompt with a 400 instead of returning a completion.
            if "content_filter" in str(getattr(error, "code", "")) or "content management policy" in str(error):
                raise ContentFiltered(str(error)) from error
            raise
        choice = response.choices[0]
        if choice.finish_reason == "content_filter":
            raise ContentFiltered("completion filtered")
        text = (choice.message.content or "").strip()
        if choice.finish_reason == "length" or not text:
            raise ModelError(f"no usable answer (finish_reason={choice.finish_reason})")
        usage = response.usage
        details = getattr(usage, "completion_tokens_details", None)
        return ChatResult(
            text=text,
            model=response.model,
            usage={
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "reasoning_tokens": getattr(details, "reasoning_tokens", 0) or 0,
            },
        )
