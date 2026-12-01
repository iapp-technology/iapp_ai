# SPDX-License-Identifier: Apache-2.0
"""NLP Core in iapp-ai: OpenThai2.0-NLP-Core-Lite, one model for the core Thai NLP tasks on the CPU.

Sentences, clauses, words, POS tags, named entities, dependency trees and constituency trees. The model is a package
of its own, ``openthai2.0-nlp-core-lite``, which ``pip install "iapp-ai[nlp]"`` installs. It stays apart from the
word segmenter of ``iapp_ai.nlp`` (OpenThai2.0-LATTE-WordSeg-Lite): the functions here give NLP Core's outputs, and
``iapp_ai.nlp.word_tokenize`` and the other functions of the segmenter keep theirs.

    from iapp_ai.nlp import core

    doc = core.analyze("นักเรียนอ่านหนังสือในห้องสมุด")   # every task, one Document
    core.pos_tag("นักเรียนอ่านหนังสือในห้องสมุด")         # one task

The functions, their arguments and their types are those of the model package (its HANDOFF.md has them all).
``NLPCore`` here also takes ``extra_words``, the name iapp-ai uses for dictionary hints.
"""

try:
    import openthai_nlp_core_lite as _model
except ImportError as e:  # the base install of iapp-ai has no model
    raise ImportError('NLP Core needs the nlp extra of iapp-ai: pip install "iapp-ai[nlp]"') from e

from openthai_nlp_core_lite import (
    TASKS,
    Document,
    Entity,
    Sentence,
    Span,
    Word,
    analyze,
    analyze_batch,
    clause_spans,
    clause_tokenize,
    constituency_parse,
    dependency_parse,
    ner,
    ner_batch,
    pos_tag,
    sent_spans,
    sent_tokenize,
    to_conllu,
    tokenize,
    tokenize_batch,
    tokenize_nbest,
    word_tokenize,
    word_trees,
)

__version__ = _model.__version__  # the version of the model package

__all__ = [
    "NLPCore",
    "TASKS",
    "Document",
    "Sentence",
    "Word",
    "Entity",
    "Span",
    "analyze",
    "analyze_batch",
    "sent_tokenize",
    "sent_spans",
    "clause_tokenize",
    "clause_spans",
    "word_tokenize",
    "tokenize",
    "tokenize_batch",
    "tokenize_nbest",
    "pos_tag",
    "ner",
    "ner_batch",
    "dependency_parse",
    "constituency_parse",
    "word_trees",
    "to_conllu",
]


class NLPCore(_model.NLPCore):
    """One NLP Core with its own options. The module functions above share one default instance.

    threads: CPU threads of ONNX Runtime (1 by default).
    extra_words: words the model may read as dictionary words (hints, not forced cuts), as in ``Tokenizer``.
        ``user_words``, the name in the model package, is the same; give one of the two.
    max_sentence_words: the longest sentence the parsers take whole (300 by default); a longer one is split.
    """

    def __init__(self, model_dir=None, threads=1, extra_words=None, max_sentence_words=None, *, user_words=None):
        if extra_words is not None and user_words is not None:
            raise TypeError("give extra_words or user_words, not both")
        words = extra_words if extra_words is not None else user_words
        options = {} if max_sentence_words is None else {"max_sentence_words": max_sentence_words}
        super().__init__(model_dir, threads, user_words=() if words is None else words, **options)
