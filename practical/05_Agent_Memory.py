"""
Practical 05: Agent Memory (Short-Term & Long-Term) Demo
Project: GenAI Study Assistant (Codomax Internship Module 06)

Purpose:
    Demonstrates how a GenAI Study Assistant remembers context across turns:
      - Short-term memory: a sliding window of recent chat messages.
      - Long-term memory : persistent student profile facts (name, style,
                           exam topic, weak areas).

How to run:
    python 05_Agent_Memory.py
"""

from collections import deque
import re
from typing import Deque, Dict, List


# ---------------------------------------------------------------------------
# 1. Agent Memory Class
# ---------------------------------------------------------------------------
class AgentMemory:
    """Stores both recent conversation turns and key long-term student facts."""

    def __init__(self, max_short_term_messages: int = 4) -> None:
        # deque automatically drops the oldest messages when maxlen is exceeded
        self.short_term: Deque[Dict[str, str]] = deque(maxlen=max_short_term_messages)
        self.long_term: Dict[str, object] = {
            "student_name": None,
            "exam_topic": None,
            "learning_style": None,
            "weak_topics": [],
        }

    def add_message(self, role: str, content: str) -> None:
        """Adds a message ('user' or 'assistant') to short-term buffer memory."""
        self.short_term.append({"role": role, "content": content})

    def update_fact(self, key: str, value: str) -> None:
        """Saves a single long-term fact about the student."""
        self.long_term[key] = value

    def add_weak_topic(self, topic: str) -> None:
        """Appends a topic to the student's weak_topics list if not already saved."""
        weak_list: List[str] = self.long_term["weak_topics"]  # type: ignore[assignment]
        if topic not in weak_list:
            weak_list.append(topic)

    def build_context(self) -> str:
        """Combines long-term profile + recent messages into a prompt context."""
        profile_lines = [
            f"- Student name   : {self.long_term['student_name'] or 'Unknown'}",
            f"- Exam topic     : {self.long_term['exam_topic'] or 'Not set'}",
            f"- Learning style : {self.long_term['learning_style'] or 'Not set'}",
            f"- Weak topics    : {', '.join(self.long_term['weak_topics']) or 'None yet'}",
        ]
        history_lines = [
            f"  {msg['role'].capitalize()}: {msg['content']}"
            for msg in self.short_term
        ]
        return (
            "Long-Term Profile:\n"
            + "\n".join(profile_lines)
            + "\nRecent Chat Buffer:\n"
            + ("\n".join(history_lines) if history_lines else "  (empty)")
        )


# ---------------------------------------------------------------------------
# 2. Memory-Enabled Study Assistant
# ---------------------------------------------------------------------------
class MemoryStudyAssistant:
    """Mock assistant that extracts facts and uses memory to personalize replies."""

    def __init__(self, max_short_term_messages: int = 4) -> None:
        self.memory = AgentMemory(max_short_term_messages=max_short_term_messages)

    def _extract_and_store_facts(self, user_text: str) -> None:
        """Simple rule-based extractor simulating LLM memory extraction."""
        name_match = re.search(r"my name is ([A-Za-z]+)", user_text, re.IGNORECASE)
        if name_match:
            self.memory.update_fact("student_name", name_match.group(1).title())

        exam_match = re.search(
            r"preparing for (?:my |the )?([A-Za-z0-9\s]+?) exam",
            user_text,
            re.IGNORECASE,
        )
        if exam_match:
            self.memory.update_fact("exam_topic", exam_match.group(1).strip())

        if "visual" in user_text.lower() or "diagram" in user_text.lower():
            self.memory.update_fact("learning_style", "visual examples and diagrams")
        elif "example" in user_text.lower():
            self.memory.update_fact("learning_style", "hands-on code examples")

        weak_match = re.search(
            r"struggle with ([A-Za-z0-9\s]+?)(?:\.|$)", user_text, re.IGNORECASE
        )
        if weak_match:
            self.memory.add_weak_topic(weak_match.group(1).strip())

    def chat(self, user_text: str) -> str:
        """Processes a turn, updates memory, and generates a personalized reply."""
        self._extract_and_store_facts(user_text)
        self.memory.add_message("user", user_text)

        name = self.memory.long_term["student_name"] or "there"
        exam = self.memory.long_term["exam_topic"]
        style = self.memory.long_term["learning_style"]
        weak_topics: List[str] = self.memory.long_term["weak_topics"]  # type: ignore[assignment]

        text_lower = user_text.lower()
        if "what should i study" in text_lower or "recommend" in text_lower:
            focus = weak_topics[0] if weak_topics else (exam or "core concepts")
            tip = f" using {style}" if style else ""
            reply = f"{name}, I recommend focusing on {focus}{tip}."
        elif "who am i" in text_lower or "remember" in text_lower:
            parts = [f"Your name is {name}."]
            if exam:
                parts.append(f"You are preparing for your {exam} exam.")
            if style:
                parts.append(f"You learn best with {style}.")
            if weak_topics:
                parts.append(f"You want extra practice on: {', '.join(weak_topics)}.")
            reply = " ".join(parts)
        else:
            reply = f"Got it, {name}! I have updated your study context."

        self.memory.add_message("assistant", reply)
        return reply


# ---------------------------------------------------------------------------
# 3. Demonstration
# ---------------------------------------------------------------------------
def main() -> None:
    print("=" * 60)
    print("GenAI Study Assistant - 05: Agent Memory Demo (Offline)")
    print("=" * 60)

    # Short-term buffer keeps only the last 4 messages (2 full turns)
    assistant = MemoryStudyAssistant(max_short_term_messages=4)

    conversation = [
        "Hi, my name is Priya and I am preparing for my GenAI exam.",
        "I learn best with visual diagrams.",
        "I struggle with RAG retrieval scoring.",
        "What should I study next?",
        "Do you remember everything about me?",
    ]

    for turn, message in enumerate(conversation, start=1):
        print(f"\n--- Turn {turn} ---")
        print(f"Student  : {message}")
        response = assistant.chat(message)
        print(f"Assistant: {response}")

    print("\n" + "=" * 60)
    print("Final Memory Snapshot (Notice short-term buffer holds only last 4 messages,")
    print("while long-term facts from Turn 1 are still preserved!):")
    print("=" * 60)
    print(assistant.memory.build_context())
    print("\nDemo completed successfully!")


if __name__ == "__main__":
    main()
