"""
Practical 02: Prompt Engineering (Mock Demo)
Project: GenAI Study Assistant (Codomax Internship Module 06)

Purpose:
    Demonstrates five foundational prompt engineering techniques used to guide
    a GenAI Study Assistant toward clearer, more accurate, and better-formatted
    study help:
      1. Zero-shot prompting
      2. Role / Persona prompting
      3. Few-shot prompting
      4. Chain-of-thought (step-by-step) prompting
      5. Structured output prompting (JSON-like study card)

How to run:
    python 02_Prompt_Engineering.py
"""

import json


# ---------------------------------------------------------------------------
# 1. Prompt Builder Functions
# ---------------------------------------------------------------------------
def build_zero_shot_prompt(topic: str) -> str:
    """Direct question with no examples or extra role instructions."""
    return f"Explain the concept of {topic}."


def build_role_prompt(topic: str, audience: str = "a first-year student") -> str:
    """Assigns a clear role, audience, and tone."""
    return (
        f"You are an encouraging computer science tutor teaching {audience}. "
        f"Explain {topic} in 2-3 simple sentences using an everyday analogy."
    )


def build_few_shot_prompt(term: str) -> str:
    """Shows example input-output pairs so the model follows the exact pattern."""
    return (
        "Convert each programming term into a one-line flashcard.\n\n"
        "Term: Variable\n"
        "Flashcard: A labeled box in memory that stores a value.\n\n"
        "Term: Loop\n"
        "Flashcard: A structure that repeats a block of code multiple times.\n\n"
        f"Term: {term}\n"
        "Flashcard:"
    )


def build_cot_prompt(question: str) -> str:
    """Encourages step-by-step reasoning before giving the final answer."""
    return (
        "Solve the study problem below. Think step by step, show your work, "
        "and end with a clear 'Final Answer:' line.\n\n"
        f"Problem: {question}"
    )


def build_structured_prompt(topic: str) -> str:
    """Requests output in a predictable JSON format for easy app parsing."""
    return (
        f"Create a study card for '{topic}'. "
        "Respond ONLY with valid JSON containing the keys: "
        "'topic', 'definition', 'example', and 'quiz_question'."
    )


# ---------------------------------------------------------------------------
# 2. Mock LLM Responder (Demonstrates how outputs change by technique)
# ---------------------------------------------------------------------------
def mock_llm_respond(technique: str, prompt: str) -> str:
    """Returns a realistic mock output matching the prompt engineering style."""
    if technique == "Zero-Shot":
        return (
            "A stack is a linear data structure that follows the Last-In, "
            "First-Out (LIFO) principle."
        )

    if technique == "Role Prompting":
        return (
            "Think of a stack like a pile of cafeteria plates. You always put a "
            "new plate on top and take the top plate off first—that is LIFO "
            "(Last-In, First-Out)!"
        )

    if technique == "Few-Shot":
        return "A collection of items where the last item added is the first item removed."

    if technique == "Chain-of-Thought":
        return (
            "Step 1: Start with an empty stack: []\n"
            "Step 2: Push 10 -> [10]\n"
            "Step 3: Push 20 -> [10, 20]\n"
            "Step 4: Pop once -> removes 20 (the last item added).\n"
            "Step 5: Remaining stack is [10].\n"
            "Final Answer: 20 is popped first, leaving [10]."
        )

    if technique == "Structured Output (JSON)":
        card = {
            "topic": "Stack Data Structure",
            "definition": "A linear collection that follows Last-In, First-Out (LIFO).",
            "example": "Browser back button history or Undo (Ctrl+Z) in a text editor.",
            "quiz_question": "If you push A, B, then C onto a stack, which item pops first?",
        }
        return json.dumps(card, indent=2)

    return f"Mock response for prompt: {prompt}"


# ---------------------------------------------------------------------------
# 3. Demonstration
# ---------------------------------------------------------------------------
def main() -> None:
    print("=" * 60)
    print("GenAI Study Assistant - 02: Prompt Engineering Demo (Mock)")
    print("=" * 60)

    demos = [
        ("Zero-Shot", build_zero_shot_prompt("a stack data structure")),
        ("Role Prompting", build_role_prompt("a stack data structure")),
        ("Few-Shot", build_few_shot_prompt("Stack")),
        (
            "Chain-of-Thought",
            build_cot_prompt(
                "You push 10 and then 20 onto an empty stack, then pop once. "
                "Which value is removed and what remains?"
            ),
        ),
        ("Structured Output (JSON)", build_structured_prompt("Stack Data Structure")),
    ]

    for technique, prompt in demos:
        print(f"\n[{technique}]")
        print("Prompt sent:")
        print(prompt)
        print("\nMock LLM response:")
        response = mock_llm_respond(technique, prompt)
        print(response)

        # Show how structured JSON output can be parsed directly by Python
        if technique == "Structured Output (JSON)":
            parsed_card = json.loads(response)
            print(f"\nParsed quiz question -> {parsed_card['quiz_question']}")

        print("-" * 60)

    print("Demo completed successfully!")


if __name__ == "__main__":
    main()
