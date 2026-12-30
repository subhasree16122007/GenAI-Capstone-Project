"""
Practical 04: Tool Calling (Function Execution) Demo
Project: GenAI Study Assistant (Codomax Internship Module 06)

Purpose:
    Demonstrates how a GenAI Study Assistant can decide *when* to call a Python
    function (tool), pass structured arguments, run the tool safely, and turn
    the tool output into a helpful final response.

How to run:
    python 04_Tool_Calling.py
"""

import ast
import operator
import re
from typing import Any, Callable, Dict, List, Optional


# ---------------------------------------------------------------------------
# 1. Safe Math Helper (avoids unsafe eval)
# ---------------------------------------------------------------------------
SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _safe_eval_node(node: ast.AST) -> float:
    """Evaluates basic arithmetic AST nodes safely."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in SAFE_OPERATORS:
        return SAFE_OPERATORS[type(node.op)](
            _safe_eval_node(node.left), _safe_eval_node(node.right)
        )
    if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_OPERATORS:
        return SAFE_OPERATORS[type(node.op)](_safe_eval_node(node.operand))
    raise ValueError("Unsupported math expression.")


# ---------------------------------------------------------------------------
# 2. Tool Functions the Study Assistant Can Call
# ---------------------------------------------------------------------------
def calculate_expression(expression: str) -> Dict[str, Any]:
    """Calculates a basic arithmetic expression safely."""
    parsed = ast.parse(expression.strip(), mode="eval")
    result = _safe_eval_node(parsed.body)
    return {"expression": expression, "result": round(result, 4)}


def lookup_glossary(term: str) -> Dict[str, str]:
    """Looks up a common AI or programming term in a local glossary."""
    glossary = {
        "token": "A small chunk of text (word or sub-word) processed by an LLM.",
        "embedding": "A numeric vector representing the meaning of text.",
        "hallucination": "A confident but factually incorrect answer from an AI model.",
        "api": "Application Programming Interface: rules allowing software to talk.",
    }
    key = term.strip().lower()
    definition = glossary.get(key, f"No glossary entry found for '{term}'.")
    return {"term": term, "definition": definition}


def create_study_schedule(topic: str, days: int = 3) -> Dict[str, Any]:
    """Builds a simple day-by-day study plan for a topic."""
    days = max(1, min(days, 7))
    activities = [
        f"Learn core definitions and concepts of {topic}",
        f"Practice examples and short exercises on {topic}",
        f"Take a self-quiz and review weak areas in {topic}",
        f"Build a small mini-project using {topic}",
        f"Teach {topic} out loud to reinforce memory",
        f"Review summary notes and flashcards for {topic}",
        f"Do a final timed revision test on {topic}",
    ]
    plan = [f"Day {i + 1}: {activities[i]}" for i in range(days)]
    return {"topic": topic, "days": days, "plan": plan}


def check_quiz_score(correct: int, total: int) -> Dict[str, Any]:
    """Calculates quiz percentage and encouraging feedback."""
    if total <= 0:
        return {"error": "Total questions must be greater than zero."}
    percentage = round((correct / total) * 100, 1)
    if percentage >= 85:
        feedback = "Excellent mastery!"
    elif percentage >= 65:
        feedback = "Good progress—review the questions you missed."
    else:
        feedback = "Keep practicing—try reviewing the core concepts again."
    return {
        "correct": correct,
        "total": total,
        "percentage": percentage,
        "feedback": feedback,
    }


# ---------------------------------------------------------------------------
# 3. Tool Registry (Schemas + Callable Mapping)
# ---------------------------------------------------------------------------
TOOL_FUNCTIONS: Dict[str, Callable[..., Dict[str, Any]]] = {
    "calculate_expression": calculate_expression,
    "lookup_glossary": lookup_glossary,
    "create_study_schedule": create_study_schedule,
    "check_quiz_score": check_quiz_score,
}

TOOL_SCHEMAS: List[Dict[str, Any]] = [
    {
        "name": "calculate_expression",
        "description": "Safely evaluate basic arithmetic expressions.",
        "parameters": {"expression": "str"},
    },
    {
        "name": "lookup_glossary",
        "description": "Look up a beginner definition for a CS or GenAI term.",
        "parameters": {"term": "str"},
    },
    {
        "name": "create_study_schedule",
        "description": "Generate a multi-day study plan for a topic.",
        "parameters": {"topic": "str", "days": "int"},
    },
    {
        "name": "check_quiz_score",
        "description": "Calculate quiz percentage and give study feedback.",
        "parameters": {"correct": "int", "total": "int"},
    },
]


# ---------------------------------------------------------------------------
# 4. Mock Tool Router (Simulates LLM choosing a tool + arguments)
# ---------------------------------------------------------------------------
def mock_llm_plan_tool_call(user_message: str) -> Optional[Dict[str, Any]]:
    """Inspects the message and returns a mock tool call dictionary."""
    msg = user_message.lower()

    # Check quiz score pattern like "17 out of 20"
    score_match = re.search(r"(\d+)\s*(?:out of|/)\s*(\d+)", msg)
    if score_match and ("score" in msg or "quiz" in msg):
        return {
            "tool": "check_quiz_score",
            "arguments": {
                "correct": int(score_match.group(1)),
                "total": int(score_match.group(2)),
            },
        }

    # Check study schedule request
    if "schedule" in msg or "plan" in msg:
        days_match = re.search(r"(\d+)\s*day", msg)
        days = int(days_match.group(1)) if days_match else 3
        topic_match = re.search(r"for\s+([a-z0-9\s]+)$", msg)
        topic = topic_match.group(1).strip().title() if topic_match else "Python"
        return {
            "tool": "create_study_schedule",
            "arguments": {"topic": topic, "days": days},
        }

    # Check glossary definition request
    if "define" in msg or "what is a" in msg or "meaning of" in msg:
        for word in ["token", "embedding", "hallucination", "api"]:
            if word in msg:
                return {"tool": "lookup_glossary", "arguments": {"term": word}}

    # Check arithmetic expression
    math_match = re.search(r"([0-9\.\s\+\-\*\/\(\)]+)", user_message)
    if math_match and any(op in math_match.group(1) for op in "+-*/"):
        return {
            "tool": "calculate_expression",
            "arguments": {"expression": math_match.group(1).strip()},
        }

    return None


def run_study_agent(user_message: str) -> str:
    """Runs the tool-calling loop: plan -> execute tool -> format reply."""
    tool_call = mock_llm_plan_tool_call(user_message)

    if tool_call is None:
        return (
            "Assistant (no tool needed): I can help calculate math, define AI terms, "
            "create study plans, or grade your quiz score!"
        )

    tool_name = tool_call["tool"]
    arguments = tool_call["arguments"]
    print(f"  -> LLM selected tool : {tool_name}")
    print(f"  -> Arguments         : {arguments}")

    func = TOOL_FUNCTIONS[tool_name]
    result = func(**arguments)
    print(f"  -> Tool output       : {result}")

    # Convert structured tool output into a friendly student-facing answer
    if tool_name == "calculate_expression":
        return f"The answer to {result['expression']} is {result['result']}."
    if tool_name == "lookup_glossary":
        return f"{result['term'].title()}: {result['definition']}"
    if tool_name == "create_study_schedule":
        lines = "\n    ".join(result["plan"])
        return f"Here is your {result['days']}-day plan for {result['topic']}:\n    {lines}"
    if tool_name == "check_quiz_score":
        return (
            f"You scored {result['correct']}/{result['total']} "
            f"({result['percentage']}%). {result['feedback']}"
        )
    return str(result)


# ---------------------------------------------------------------------------
# 5. Demonstration
# ---------------------------------------------------------------------------
def main() -> None:
    print("=" * 60)
    print("GenAI Study Assistant - 04: Tool Calling Demo (Offline)")
    print("=" * 60)
    print(f"Registered tools: {[tool['name'] for tool in TOOL_SCHEMAS]}\n")

    user_requests = [
        "What is (18 + 6) * 2?",
        "Define embedding for me.",
        "Make a 3 day study plan for RAG",
        "I got 17 out of 20 on my quiz score!",
        "Hello, how are you?",
    ]

    for request in user_requests:
        print(f"User: {request}")
        reply = run_study_agent(request)
        print(f"Assistant: {reply}")
        print("-" * 60)

    print("Demo completed successfully!")


if __name__ == "__main__":
    main()
