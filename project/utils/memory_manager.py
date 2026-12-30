"""
Memory Manager Module.

Maintains both:
  1. Short-term memory: sliding-window buffer of recent chat messages.
  2. Long-term session memory: student profile facts (name, focus topic,
     learning style, weak areas) remembered during the session.

Extends the design practiced in `practical/05_Agent_Memory.py`.
"""

from dataclasses import dataclass, field
from typing import Dict, List
import re


@dataclass
class SessionMemory:
    """Stores conversation history and persistent session profile facts."""

    max_context_messages: int = 8
    messages: List[Dict[str, object]] = field(default_factory=list)
    profile: Dict[str, object] = field(
        default_factory=lambda: {
            "student_name": "",
            "goal_topic": "",
            "learning_style": "Simple explanations with examples",
            "weak_topics": [],
        }
    )

    def add_message(self, role: str, content: str, is_mock: bool = False) -> None:
        """Appends a chat message and automatically extracts helpful study facts."""
        self.messages.append({"role": role, "content": content, "is_mock": is_mock})
        if role == "user":
            self._extract_facts(content)

    def _extract_facts(self, text: str) -> None:
        """Lightweight rule-based fact extraction for session personalization."""
        name_match = re.search(r"my name is ([A-Za-z]+)", text, re.IGNORECASE)
        if name_match:
            self.profile["student_name"] = name_match.group(1).title()

        goal_match = re.search(
            r"(?:preparing for|studying for|learning)\s+(?:my |the )?([A-Za-z0-9\s\-]{2,40}?)(?:\.|,|$| exam)",
            text,
            re.IGNORECASE,
        )
        if goal_match:
            self.profile["goal_topic"] = goal_match.group(1).strip()

        weak_match = re.search(
            r"(?:struggle with|confused about|weak in)\s+([A-Za-z0-9\s\-]{2,40}?)(?:\.|,|$)",
            text,
            re.IGNORECASE,
        )
        if weak_match:
            topic = weak_match.group(1).strip()
            weak_list: List[str] = self.profile["weak_topics"]  # type: ignore[assignment]
            if topic and topic not in weak_list:
                weak_list.append(topic)

    def update_profile(
        self,
        student_name: str = "",
        goal_topic: str = "",
        learning_style: str = "",
        weak_topics_csv: str = "",
    ) -> None:
        """Updates profile values manually from the UI."""
        self.profile["student_name"] = student_name.strip()
        self.profile["goal_topic"] = goal_topic.strip()
        if learning_style.strip():
            self.profile["learning_style"] = learning_style.strip()
        self.profile["weak_topics"] = [
            item.strip() for item in weak_topics_csv.split(",") if item.strip()
        ]

    def get_recent_messages(self) -> List[Dict[str, object]]:
        """Returns the most recent messages inside the short-term buffer window."""
        return self.messages[-self.max_context_messages :]

    def build_context_instruction(self) -> str:
        """Formats profile facts and recent chat turns for LLM system context."""
        weak_list: List[str] = self.profile["weak_topics"]  # type: ignore[assignment]
        parts = [
            "You are a helpful, beginner-friendly GenAI Study Assistant.",
            "Adapt your answers using the student session context below:",
            f"- Student name: {self.profile['student_name'] or 'Not provided'}",
            f"- Focus / Exam topic: {self.profile['goal_topic'] or 'General study'}",
            f"- Preferred style: {self.profile['learning_style']}",
            f"- Weak topics to reinforce: {', '.join(weak_list) if weak_list else 'None noted yet'}",
        ]

        recent = self.get_recent_messages()
        if recent:
            parts.append("\nRecent conversation context:")
            for msg in recent[-6:]:
                role_label = "Student" if msg["role"] == "user" else "Assistant"
                snippet = str(msg["content"])[:300].replace("\n", " ")
                parts.append(f"  {role_label}: {snippet}")

        return "\n".join(parts)

    def clear_chat(self) -> None:
        """Clears only the short-term chat messages while keeping profile facts."""
        self.messages.clear()

    def clear_all_memory(self) -> None:
        """Resets both chat history and long-term session profile."""
        self.messages.clear()
        self.profile = {
            "student_name": "",
            "goal_topic": "",
            "learning_style": "Simple explanations with examples",
            "weak_topics": [],
        }
