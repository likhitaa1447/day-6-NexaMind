from app.core.context_manager import ContextManager, estimate_tokens


def test_context_manager_keeps_recent_and_relevant_chunks():
    manager = ContextManager(context_limit=10000)
    result = manager.build(
        system_instruction="Use only grounded context.",
        recent_messages=[
            ("user", "What is the policy?"),
            ("assistant", "It requires review."),
        ],
        retrieved_chunks=[
            {
                "document_name": "policy.pdf",
                "page_number": 3,
                "text": "A quarterly review is required.",
            }
        ],
        current_question="Which review is required?",
    )

    assert "What is the policy?" in result.prompt
    assert "quarterly review" in result.prompt
    assert "Which review is required?" in result.prompt
    assert result.retrieved_chunks_used == 1
    assert result.estimated_tokens == estimate_tokens(result.prompt)


def test_estimate_tokens_never_returns_zero():
    assert estimate_tokens("") >= 1
