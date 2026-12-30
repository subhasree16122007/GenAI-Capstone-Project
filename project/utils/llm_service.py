"""
Gemini LLM Service Module.

Uses the current `google-genai` SDK (>= 3.8.0) and the modern Interactions API
(`client.interactions.create`).

Key reliability guarantees:
  - Uses `thinking_level="low"` instead of a small `max_output_tokens` cap so
    Gemini 4 reasoning tokens never truncate replies into empty output.
  - Extracts text from both `interaction.output_text` and `interaction.steps`
    (`model_output` -> `content` -> `text`) as a safe fallback.
  - Inspects `interaction.status` and `interaction.error`.
  - Clearly distinguishes:
      * Live Gemini output (`is_mock=False, is_error=False`)
      * Live API errors (`is_mock=False, is_error=True`) — NEVER silently
        replaced with mock responses!
      * Explicit Demo Mode / missing API key (`is_mock=True, is_error=False`)
  - Never prints, logs, or exposes API keys.
"""

from dataclasses import dataclass
from typing import Any, List, Optional

try:
    from google import genai
    GENAI_AVAILABLE = True
except ImportError:
    genai = None  # type: ignore[assignment]
    GENAI_AVAILABLE = False

PLACEHOLDER_KEYS = {
    "",
    "your_gemini_api_key_here",
    "YOUR_API_KEY",
    "replace_with_your_key",
}


@dataclass
class GenerationResult:
    """Standardized response returned by GeminiService."""

    text: str
    model: str
    is_mock: bool = False
    is_error: bool = False
    interaction_id: Optional[str] = None
    notice: Optional[str] = None


def _get_attr_or_key(obj: Any, name: str, default: Any = None) -> Any:
    """Safely reads an attribute or dictionary key from SDK objects."""
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _extract_interaction_text(interaction: Any) -> str:
    """
    Extracts generated text reliably from a Gemini Interaction response.
    Checks the convenience property `output_text` first, then falls back to
    scanning `steps` for `model_output` text parts.
    """
    direct_text = _get_attr_or_key(interaction, "output_text", None)
    if isinstance(direct_text, str) and direct_text.strip():
        return direct_text.strip()

    collected: List[str] = []
    steps = _get_attr_or_key(interaction, "steps", None) or []
    for step in steps:
        step_type = _get_attr_or_key(step, "type", "")
        if step_type != "model_output":
            continue
        contents = _get_attr_or_key(step, "content", None) or []
        for item in contents:
            item_type = _get_attr_or_key(item, "type", "")
            text = _get_attr_or_key(item, "text", None)
            if item_type == "text" and isinstance(text, str) and text.strip():
                collected.append(text.strip())

    if collected:
        return "\n".join(collected)

    return ""


class GeminiService:
    """Wrapper around Google Gemini Interactions API and Embeddings API."""

    def __init__(
        self,
        api_key: str = "",
        model: str = "gemini-4-hydrogen",
        embedding_model: str = "gemini-embedding-001",
        force_demo: bool = False,
    ) -> None:
        self.api_key = api_key.strip()
        self.model = model.strip() or "gemini-4-hydrogen"
        self.embedding_model = embedding_model.strip() or "gemini-embedding-001"
        self.force_demo = force_demo
        self._client = None

        if self.is_live_ready:
            self._client = genai.Client(api_key=self.api_key)

    @property
    def has_valid_key(self) -> bool:
        return self.api_key not in PLACEHOLDER_KEYS

    @property
    def is_live_ready(self) -> bool:
        """True if live mode is allowed, google-genai is installed, and a key is set."""
        return (not self.force_demo) and GENAI_AVAILABLE and self.has_valid_key

    def _unavailable_reason(self) -> str:
        if self.force_demo:
            return "Demo Mode is enabled in the sidebar."
        if not GENAI_AVAILABLE:
            return (
                "The `google-genai` package is not installed. "
                "Run `pip install -r requirements.txt` to enable live Gemini responses."
            )
        if not self.has_valid_key:
            return (
                "No `GEMINI_API_KEY` is configured yet. Add it to your `.env` file "
                "or enter it in the sidebar for live Gemini responses."
            )
        return "Live Gemini API is temporarily unavailable."

    def _create_interaction(
        self,
        prompt: str,
        system_instruction: str,
        previous_interaction_id: Optional[str],
        max_output_tokens: Optional[int],
    ) -> Any:
        """Executes a single Interactions API call using safe Gemini 4 settings."""
        generation_config: dict = {"thinking_level": "low"}
        if max_output_tokens is not None and max_output_tokens > 0:
            generation_config["max_output_tokens"] = max_output_tokens

        kwargs: dict = {
            "model": self.model,
            "input": prompt,
            "system_instruction": system_instruction,
            "generation_config": generation_config,
        }
        if previous_interaction_id:
            kwargs["previous_interaction_id"] = previous_interaction_id

        return self._client.interactions.create(**kwargs)  # type: ignore[union-attr]

    def generate(
        self,
        prompt: str,
        system_instruction: str = (
            "You are a clear, supportive, beginner-friendly GenAI Study Assistant. "
            "Explain concepts accurately using structured formatting."
        ),
        previous_interaction_id: Optional[str] = None,
        max_output_tokens: Optional[int] = None,
        mock_hint: Optional[str] = None,
    ) -> GenerationResult:
        """
        Generates a text response using Gemini Interactions API.

        - In Demo Mode or when no API key is configured, returns clearly
          labelled DEMO OUTPUT (`is_mock=True`).
        - In Live Mode, NEVER silently substitutes mock responses on failure;
          instead returns a clear error result (`is_error=True`).
        - Does NOT enforce a small `max_output_tokens` cap by default so
          Gemini 4 thinking tokens never truncate the visible answer.
        """
        if not self.is_live_ready or self._client is None:
            return self._build_mock_response(
                prompt=prompt,
                reason=self._unavailable_reason(),
                mock_hint=mock_hint,
            )

        try:
            interaction = self._create_interaction(
                prompt=prompt,
                system_instruction=system_instruction,
                previous_interaction_id=previous_interaction_id,
                max_output_tokens=max_output_tokens,
            )
        except Exception as first_exc:
            # If chaining with a previous interaction ID failed, retry once cleanly
            if previous_interaction_id:
                try:
                    interaction = self._create_interaction(
                        prompt=prompt,
                        system_instruction=system_instruction,
                        previous_interaction_id=None,
                        max_output_tokens=max_output_tokens,
                    )
                except Exception as retry_exc:
                    return self._build_error_response(retry_exc)
            else:
                return self._build_error_response(first_exc)

        status = str(_get_attr_or_key(interaction, "status", "completed") or "").lower()
        output_text = _extract_interaction_text(interaction)

        # If model stopped early with empty text (e.g., token limit), retry once without cap
        if not output_text and status == "incomplete" and max_output_tokens is not None:
            try:
                interaction = self._create_interaction(
                    prompt=prompt,
                    system_instruction=system_instruction,
                    previous_interaction_id=None,
                    max_output_tokens=None,
                )
                status = str(_get_attr_or_key(interaction, "status", "completed") or "").lower()
                output_text = _extract_interaction_text(interaction)
            except Exception as retry_exc:
                return self._build_error_response(retry_exc)

        if output_text:
            return GenerationResult(
                text=output_text,
                model=self.model,
                is_mock=False,
                is_error=False,
                interaction_id=_get_attr_or_key(interaction, "id", None),
            )

        # Explicit diagnostic message — never silently replaced with mock data
        api_error = _get_attr_or_key(interaction, "error", None)
        if status in {"failed", "cancelled"} or api_error:
            detail = f" ({api_error})" if api_error else ""
            return GenerationResult(
                text=(
                    f"Gemini API returned status **`{status or 'error'}`**{detail}. "
                    "Please check your API key, model selection, or try again."
                ),
                model=self.model,
                is_mock=False,
                is_error=True,
                notice=f"Interaction status: {status}",
            )

        if status == "incomplete":
            return GenerationResult(
                text=(
                    "The Gemini response was cut short (`status=incomplete`) before producing text. "
                    "Try a shorter prompt or switch to `gemini-3.5-flash-lite`."
                ),
                model=self.model,
                is_mock=False,
                is_error=True,
                notice="Response ended with status=incomplete and no text parts.",
            )

        return GenerationResult(
            text=(
                "Gemini completed the request without returning text content "
                f"(status=`{status or 'unknown'}`). This can happen due to content/safety "
                "filtering or an unsupported model setting. Try rephrasing your question."
            ),
            model=self.model,
            is_mock=False,
            is_error=True,
            notice="No text found in output_text or model_output steps.",
        )

    def _build_error_response(self, exc: Exception) -> GenerationResult:
        """Formats a real API error without exposing any API key."""
        err_name = exc.__class__.__name__
        err_msg = str(exc)
        # Defensive redaction in case an upstream error echoes the key
        if self.has_valid_key and self.api_key in err_msg:
            err_msg = err_msg.replace(self.api_key, "[REDACTED]")
        return GenerationResult(
            text=(
                f"**Gemini API Error ({err_name}):** {err_msg}\n\n"
                "Please verify your `GEMINI_API_KEY`, network connection, model quota, "
                "or switch on **Demo Mode** in the sidebar to test with sample responses."
            ),
            model=self.model,
            is_mock=False,
            is_error=True,
            notice=f"{err_name} during live Gemini request.",
        )

    def embed_texts(self, texts: List[str]) -> Optional[List[List[float]]]:
        """
        Generates text embeddings with `gemini-embedding-001`.
        Returns None when offline or if the embedding call fails so RAG can
        explicitly indicate its fallback backend.
        """
        if not texts or not self.is_live_ready or self._client is None:
            return None

        try:
            response = self._client.models.embed_content(
                model=self.embedding_model,
                contents=texts,
            )
            embeddings = getattr(response, "embeddings", None)
            if not embeddings:
                return None
            return [list(item.values) for item in embeddings]
        except Exception:
            return None

    def _build_mock_response(
        self, prompt: str, reason: str, mock_hint: Optional[str] = None
    ) -> GenerationResult:
        """Builds a transparently labelled DEMO OUTPUT fallback response."""
        body = mock_hint if mock_hint else self._generate_demo_reply(prompt)
        return GenerationResult(
            text=body,
            model="DEMO OUTPUT (local mock)",
            is_mock=True,
            is_error=False,
            interaction_id=None,
            notice=reason,
        )

    def _generate_demo_reply(self, prompt: str) -> str:
        """Returns a helpful, realistic sample response clearly marked as DEMO OUTPUT."""
        text = prompt.strip()
        lower = text.lower()

        if "my name is" in lower:
            return (
                "**[DEMO OUTPUT — Simulated Tutor Response]**\n\n"
                "Nice to meet you! I saved your details into **Agent Memory** for this session. "
                "Ask me a follow-up question like *\"What do you remember about me?\"* or "
                "*\"What should I study next?\"* to test conversation memory!"
            )
        if "remember" in lower or "who am i" in lower or "what should i study" in lower:
            return (
                "**[DEMO OUTPUT — Simulated Memory-Aware Response]**\n\n"
                "I can see your saved profile and recent messages in the **Agent Memory** page. "
                "In live mode, Gemini uses that full context to personalize every answer. "
                "Try editing your profile in **Agent Memory** or clearing chat history to test updates."
            )
        if "rag" in lower or "retrieval" in lower:
            return (
                "**[DEMO OUTPUT — Sample Study Answer]**\n\n"
                "**Retrieval-Augmented Generation (RAG)** connects an LLM with your own documents:\n"
                "1. Extract text from a PDF.\n"
                "2. Split it into overlapping chunks.\n"
                "3. Convert chunks into embeddings and store them in a vector database (ChromaDB).\n"
                "4. Retrieve the most relevant chunks for a question and generate a grounded answer."
            )
        if "prompt" in lower or "flashcard" in lower:
            return (
                "**[DEMO OUTPUT — Sample Prompt Engineering Response]**\n\n"
                "- **One-Sentence Definition:** Clear, structured instructions that guide an LLM toward accurate, well-formatted answers.\n"
                "- **Example Flashcard:**\n"
                "  - **Q:** Why use role-based prompting?\n"
                "  - **A:** It sets the AI's tone, expertise level, and audience focus."
            )
        if "machine learning" in lower or "neural" in lower or "ai" in lower:
            return (
                "**[DEMO OUTPUT — Sample Study Answer]**\n\n"
                "Machine learning enables computers to learn patterns from data instead of relying "
                "only on hard-coded rules. Start with three core categories:\n"
                "- **Supervised Learning** (labeled data, e.g., spam detection)\n"
                "- **Unsupervised Learning** (unlabeled data, e.g., clustering)\n"
                "- **Reinforcement Learning** (learning through rewards and feedback)"
            )

        snippet = text.replace("\n", " ")
        if len(snippet) > 160:
            snippet = snippet[:160] + "..."
        return (
            "**[DEMO OUTPUT — Not generated by Gemini API]**\n\n"
            f"You asked: *\"{snippet}\"*\n\n"
            "This sample response lets you test the UI, chat history, and session memory without "
            "an API key. Add your `GEMINI_API_KEY` in `.env` (or in the sidebar) to receive live "
            "Gemini answers."
        )
