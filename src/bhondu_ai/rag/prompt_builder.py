"""Token-budget-aware RAG prompt construction with numbered source citations."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Protocol

from bhondu_ai.rag.schema import Citation, RetrievalResult

DEFAULT_SYSTEM_INSTRUCTION = (
    "Answer the user's question clearly in the same language (English, Hindi, or Hinglish). "
    "Use only the provided sources when citing facts. "
    "Do not invent facts or citations. If the sources do not contain the answer, say so clearly."
)

NO_CONTEXT_INSTRUCTION = (
    "No matching knowledge-base sources were found for this query. "
    "Do not invent facts or citations; clearly state if you cannot verify the answer."
)


class TokenEncoder(Protocol):
    """Minimal protocol satisfied by ``BPETokenizer``."""

    def encode(self, text: str) -> list[int]: ...


def default_token_counter(text: str) -> int:
    """Lightweight fallback token estimator when no tokenizer is supplied."""
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


def make_token_counter(
    tokenizer: TokenEncoder | None = None,
    token_counter: Callable[[str], int] | None = None,
) -> Callable[[str], int]:
    """Build a token-counting callable from a tokenizer, custom fn, or fallback."""
    if token_counter is not None:
        return token_counter
    if tokenizer is not None:
        return lambda text: len(tokenizer.encode(text))
    return default_token_counter


def build_rag_prompt(
    query: str,
    retrieved: Sequence[RetrievalResult],
    token_budget: int = 192,
    tokenizer: TokenEncoder | None = None,
    token_counter: Callable[[str], int] | None = None,
    system_instruction: str = DEFAULT_SYSTEM_INSTRUCTION,
) -> tuple[str, list[Citation], int]:
    """Construct a grounded prompt fitting within ``token_budget`` tokens.

    Labels included passages sequentially as ``[Source 1]``, ``[Source 2]``, ...
    and returns ``(prompt, citations, estimated_token_count)``.
    """
    if token_budget < 16:
        raise ValueError(f"token_budget must be >= 16, got {token_budget}.")

    count_tokens = make_token_counter(tokenizer=tokenizer, token_counter=token_counter)

    header = system_instruction.strip()
    footer = f"Question: {query.strip()}\nAnswer:"

    if not retrieved:
        prompt = f"{header}\n\n{NO_CONTEXT_INSTRUCTION}\n\n{footer}"
        return prompt, [], count_tokens(prompt)

    selected_blocks: list[str] = []
    citations: list[Citation] = []

    for item in retrieved:
        next_index = len(citations) + 1
        label = f"[Source {next_index}]"
        block = f"{label} ({item.title} | {item.source})\n{item.text}"

        candidate_context = "\n\n".join([*selected_blocks, block])
        candidate_prompt = f"{header}\n\nSources:\n{candidate_context}\n\n{footer}"
        if count_tokens(candidate_prompt) <= token_budget:
            selected_blocks.append(block)
            citations.append(
                Citation(
                    label=label,
                    source_index=next_index,
                    doc_id=item.doc_id,
                    chunk_id=item.chunk_id,
                    chunk_index=item.chunk_index,
                    title=item.title,
                    source=item.source,
                    score=item.score,
                    source_url=item.source_url,
                    license_name=item.license_name,
                    language=item.language,
                )
            )
            continue

        # Stop adding lower-ranked sources once the budget is reached.
        break

    if not selected_blocks:
        # Even the top passage alone exceeded token_budget; safely fall back without citing it.
        prompt = f"{header}\n\n{NO_CONTEXT_INSTRUCTION}\n\n{footer}"
        return prompt, [], count_tokens(prompt)

    final_context = "\n\n".join(selected_blocks)
    final_prompt = f"{header}\n\nSources:\n{final_context}\n\n{footer}"
    return final_prompt, citations, count_tokens(final_prompt)
