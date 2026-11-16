import pytest

from rag.retriever import RELEASE_INTENT


@pytest.mark.parametrize("question", [
    "What changed in the October release?",
    "What's new in DoohClick?",
    "Which version added the reservation feature?",
    "What was fixed in v13.2.0?",
    "Is there a changelog?",
])
def test_release_questions_detected(question):
    assert RELEASE_INTENT.search(question)


@pytest.mark.parametrize("question", [
    "How do I add an additional service to a proposal?",
    "Why is my screen offline?",
    "How do I change an agreement between tenants?",
    "Can I change the content of an order?",
])
def test_other_questions_not_detected(question):
    assert not RELEASE_INTENT.search(question)
