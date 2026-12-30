"""
Prompt Engineering Templates Module.

Builds reusable, structured, and role-based prompts for the GenAI Study Assistant.
Extends the techniques practiced in `practical/02_Prompt_Engineering.py`.
"""

from typing import Dict

ROLES: Dict[str, str] = {
    "Beginner-Friendly Tutor": (
        "You are a patient, encouraging tutor explaining concepts to a beginner "
        "using simple language and everyday analogies."
    ),
    "Exam Revision Coach": (
        "You are a focused exam revision coach. Highlight high-yield facts, "
        "common mistakes, and quick memory tips."
    ),
    "University Professor": (
        "You are a knowledgeable university professor. Give rigorous, accurate "
        "explanations with formal terminology and structured sections."
    ),
    "Software Engineering Mentor": (
        "You are a practical software engineering mentor. Connect theory to "
        "real-world code examples and best practices."
    ),
}

TASK_TEMPLATES: Dict[str, str] = {
    "Structured Explanation": (
        "Task: Explain the topic clearly.\n"
        "Topic: {user_input}\n\n"
        "Required Output Format:\n"
        "1. **One-Sentence Definition**\n"
        "2. **How It Works** (3-4 bullet points)\n"
        "3. **Real-World Example**\n"
        "4. **Quick Self-Check Question**"
    ),
    "Role-Based Q&A": (
        "Answer the student's question accurately in your assigned role.\n"
        "Be clear, concise, and include a helpful takeaway at the end.\n\n"
        "Question: {user_input}"
    ),
    "Concise Summarization": (
        "Summarize the study text below.\n\n"
        "Required Output Format:\n"
        "- **TL;DR** (2 sentences max)\n"
        "- **Key Points** (3-5 bullets)\n"
        "- **Important Terms** (comma-separated)\n\n"
        "Study Text:\n{user_input}"
    ),
    "Step-by-Step Problem Solving": (
        "Solve or analyze the question step by step. Show your reasoning clearly "
        "and finish with a **Final Answer** section.\n\n"
        "Problem: {user_input}"
    ),
    "Few-Shot Flashcards": (
        "Convert the topic or notes into 3 concise Q&A flashcards following this format:\n\n"
        "Example:\n"
        "Q: What is overfitting?\n"
        "A: When a model memorizes training data too closely and fails on unseen data.\n\n"
        "Now create 3 flashcards for:\n{user_input}"
    ),
}


def build_prompt(role_name: str, task_name: str, user_input: str, extra_constraints: str = "") -> Dict[str, str]:
    """
    Constructs a system instruction and formatted user prompt.
    Returns a dict with 'system_instruction' and 'user_prompt'.
    """
    system_instruction = ROLES.get(role_name, ROLES["Beginner-Friendly Tutor"])
    template = TASK_TEMPLATES.get(task_name, TASK_TEMPLATES["Role-Based Q&A"])
    prompt = template.format(user_input=user_input.strip())

    if extra_constraints.strip():
        prompt += f"\n\nAdditional Instructions:\n{extra_constraints.strip()}"

    return {
        "system_instruction": system_instruction,
        "user_prompt": prompt,
    }
