from dataclasses import dataclass


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


@dataclass
class ContextResult:
    prompt: str
    estimated_tokens: int
    retrieved_chunks_used: int


class ContextManager:
    def __init__(self, context_limit: int = 100000) -> None:
        self.context_limit = context_limit

    def build(
        self,
        system_instruction: str,
        recent_messages: list[tuple[str, str]],
        retrieved_chunks: list[dict],
        current_question: str,
        summary: str | None = None,
    ) -> ContextResult:
        chunks = []
        token_budget = self.context_limit - estimate_tokens(system_instruction) - estimate_tokens(current_question)
        history_budget = max(1000, token_budget // 3)
        retrieved_budget = max(2000, token_budget - history_budget)

        used_history = []
        history_tokens = 0
        if summary:
            summary_block = f"Older conversation summary:\n{summary}"
            used_history.append(summary_block)
            history_tokens += estimate_tokens(summary_block)
        for role, content in reversed(recent_messages):
            block = f"{role.upper()}: {content}"
            block_tokens = estimate_tokens(block)
            if history_tokens + block_tokens > history_budget:
                continue
            used_history.insert(0, block)
            history_tokens += block_tokens

        retrieved_tokens = 0
        used_retrieved = []
        for item in retrieved_chunks:
            source = f"[Source: {item['document_name']}, page {item.get('page_number') or 'N/A'}]"
            block = f"{source}\n{item['text']}"
            block_tokens = estimate_tokens(block)
            if retrieved_tokens + block_tokens > retrieved_budget:
                continue
            used_retrieved.append(block)
            retrieved_tokens += block_tokens

        prompt_parts = [
            "SYSTEM:",
            system_instruction,
            "CONVERSATION CONTEXT:",
            "\n".join(used_history) if used_history else "No earlier conversation.",
        ]
        if used_retrieved:
            prompt_parts.extend(["RETRIEVED DOCUMENT CONTEXT:", "\n\n".join(used_retrieved)])
        prompt_parts.extend(["USER QUESTION:", current_question])
        prompt = "\n\n".join(prompt_parts)
        return ContextResult(
            prompt=prompt,
            estimated_tokens=estimate_tokens(prompt),
            retrieved_chunks_used=len(used_retrieved),
        )
