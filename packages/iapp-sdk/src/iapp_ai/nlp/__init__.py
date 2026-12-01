"""Offline Thai NLP, no API key: word tokenizers (``iapp_ai.nlp.tokenizer``), NLP Core
(``iapp_ai.nlp.core``: sentences, POS tags, named entities and parse trees) and text utilities
(``iapp_ai.nlp.util``).

The word tokenizers and NLP Core need the models that ``pip install "iapp-ai[nlp]"`` installs;
everything else works with ``pip install iapp-ai``.
"""

from .tokenizer import Token, Tokenizer, tokenize, word_tokenize, word_tokenize_nbest
from .util import normalize

__all__ = [
    "Token",
    "Tokenizer",
    "normalize",
    "tokenize",
    "word_tokenize",
    "word_tokenize_nbest",
]


def __getattr__(name):
    """NLP Core loads on first use, so that ``import iapp_ai.nlp`` stays as light as before."""
    if name == "NLPCore":
        from .core import NLPCore

        return NLPCore
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
