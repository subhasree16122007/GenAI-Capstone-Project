"""
Practical 01: LLM Integration (Mock Demo)
Project: GenAI Study Assistant (Codomax Internship Module 06)

Purpose:
    Shows how a Python application connects to a Large Language Model (LLM)
    using a clean wrapper class. Because no API key is used in this practical,
    a MockLLMClient simulates the request/response cycle offline.

How to run:
    python 01_LLM_Integration.py
"""

from dataclasses import dataclass
from typing import Dict, Any
import time


# ---------------------------------------------------------------------------
# 1. Data Structure for LLM Responses
# ---------------------------------------------------------------------------
@dataclass
class LLMResponse:
    """Represents a standardized response returned by an LLM client."""
    model: str
    content: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: int

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


# ---------------------------------------------------------------------------
# 2. Mock LLM Client (Replaces a real API call for safe offline learning)
# ---------------------------------------------------------------------------
class MockLLMClient:
    """
    Simulates an LLM API client.
    In a future version of the GenAI Study Assistant, you can swap the logic
    inside `generate()` with a real SDK call using an environment variable
    (never hardcode API keys in source files).
    """

    def __init__(self, model: str = "mock-study-llm-v1") -> None:
        self.model = model

    def _estimate_tokens(self, text: str) -> int:
        """Rough beginner-friendly token estimate based on word count."""
        return max(1, int(len(text.split()) * 1.3))

    def _mock_generate_text(self, user_prompt: str, temperature: float) -> str:
        """Returns a helpful, deterministic mock study answer."""
        prompt_lower = user_prompt.lower()

        if "recursion" in prompt_lower:
            base_answer = (
                "Recursion is a technique where a function calls itself to solve "
                "a smaller version of the same problem. Always include a base case "
                "so the function knows when to stop."
            )
        elif "photosynthesis" in prompt_lower:
            base_answer = (
                "Photosynthesis is how green plants convert sunlight, water, and "
                "carbon dioxide into glucose (food) and oxygen inside chloroplasts."
            )
        elif "study tip" in prompt_lower or "prepare" in prompt_lower:
            base_answer = (
                "Try active recall: close your notes and explain the concept out loud "
                "or write down what you remember, then check only the gaps."
            )
        else:
            base_answer = (
                f"Here is a brief study explanation for your question: '{user_prompt}'. "
                "Break the topic into key definitions, one simple example, and a quick self-quiz."
            )

        # Show how temperature conceptually affects style
        if temperature >= 0.7:
            return base_answer + " (Creative note: imagine teaching this to a friend!)"
        return base_answer

    def generate(
        self,
        prompt: str,
        system_instruction: str = "You are a helpful GenAI Study Assistant.",
        temperature: float = 0.2,
    ) -> LLMResponse:
        """Simulates sending a prompt to an LLM and receiving a response."""
        start_time = time.perf_counter()

        # Simulate brief processing time
        time.sleep(0.05)

        answer = self._mock_generate_text(prompt, temperature)
        prompt_tokens = self._estimate_tokens(system_instruction + " " + prompt)
        completion_tokens = self._estimate_tokens(answer)
        latency_ms = int((time.perf_counter() - start_time) * 1000)

        return LLMResponse(
            model=self.model,
            content=answer,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            latency_ms=latency_ms,
        )


# ---------------------------------------------------------------------------
# 3. Application Layer: GenAI Study Assistant
# ---------------------------------------------------------------------------
class StudyAssistant:
    """High-level wrapper used by the rest of the Study Assistant app."""

    def __init__(self, client: MockLLMClient) -> None:
        self.client = client
        self.system_instruction = (
            "You are a friendly, beginner-focused GenAI Study Assistant. "
            "Explain concepts clearly and concisely."
        )

    def ask(self, question: str, temperature: float = 0.2) -> Dict[str, Any]:
        """Sends a student question to the LLM client and formats the result."""
        response = self.client.generate(
            prompt=question,
            system_instruction=self.system_instruction,
            temperature=temperature,
        )
        return {
            "question": question,
            "answer": response.content,
            "model": response.model,
            "tokens_used": response.total_tokens,
            "latency_ms": response.latency_ms,
        }


# ---------------------------------------------------------------------------
# 4. Demonstration
# ---------------------------------------------------------------------------
def main() -> None:
    print("=" * 60)
    print("GenAI Study Assistant - 01: LLM Integration Demo (Mock)")
    print("=" * 60)

    # Create the mock client and inject it into the assistant
    client = MockLLMClient(model="mock-study-llm-v1")
    assistant = StudyAssistant(client=client)

    sample_questions = [
        ("Explain recursion in Python simply.", 0.2),
        ("Summarize photosynthesis in one sentence.", 0.2),
        ("Give me a study tip for remembering formulas.", 0.8),
    ]

    for index, (question, temperature) in enumerate(sample_questions, start=1):
        print(f"\n--- Example {index} (temperature={temperature}) ---")
        result = assistant.ask(question, temperature=temperature)
        print(f"Question    : {result['question']}")
        print(f"Answer      : {result['answer']}")
        print(
            f"Metadata    : model={result['model']}, "
            f"tokens={result['tokens_used']}, latency={result['latency_ms']} ms"
        )

    print("\nDemo completed successfully!")


if __name__ == "__main__":
    main()
