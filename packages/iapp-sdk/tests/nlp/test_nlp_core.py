"""Tests of NLP Core inside iapp-ai, for tests/test_nlp_core.py of iapp-ai, with wordseg_golden.json beside it.

Run after pip install "iapp-ai[nlp]" (with openthai2.0-nlp-core-lite) and pytest:
- the word segmenter of iapp_ai.nlp gives the stored outputs of iapp-ai 2.0.0: NLP Core changes nothing there;
- iapp_ai.nlp.core has every name of FUNCTIONS.md, and its functions are those of the model package;
- import iapp_ai.nlp does not load NLP Core; NLPCore takes extra_words;
- a few outputs through iapp_ai.nlp.core, as FUNCTIONS.md shows them.
The 31 tests of the model package (test_basic.py) check every function of NLP Core in detail.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

GOLD = json.loads((Path(__file__).resolve().parent / "wordseg_golden.json").read_text(encoding="utf-8"))
NAMES = ["NLPCore", "TASKS", "Document", "Sentence", "Word", "Entity", "Span", "analyze", "analyze_batch",
         "sent_tokenize", "sent_spans", "clause_tokenize", "clause_spans", "word_tokenize", "tokenize",
         "tokenize_batch", "tokenize_nbest", "pos_tag", "ner", "ner_batch", "dependency_parse", "constituency_parse",
         "word_trees", "to_conllu"]


def test_wordseg_unchanged():
    from iapp_ai.nlp import Tokenizer, tokenize, word_tokenize, word_tokenize_nbest

    texts = GOLD["texts"]
    for unit in ("short", "long", "minimal"):
        assert [word_tokenize(t, unit=unit) for t in texts] == GOLD["word_tokenize"][unit], unit
    assert [word_tokenize(t, keep_whitespace=False) for t in texts] == GOLD["word_tokenize"]["short_no_space"]
    assert [[[x.text, x.start, x.end] for x in tokenize(t)] for t in texts] == GOLD["tokenize"]
    for t, want in zip(texts, GOLD["word_tokenize_nbest"]):
        got = word_tokenize_nbest(t, n=3)
        assert [w for w, _ in got] == [w for w, _ in want], t
        # int8 probabilities differ in the last digits between CPUs and ONNX Runtime versions
        assert all(abs(p - q) < 1e-2 for (_, p), (_, q) in zip(got, want)), t
    assert Tokenizer(unit="short").word_tokenize_batch(texts) == GOLD["Tokenizer.word_tokenize_batch"]


def test_core_names():
    import openthai_nlp_core_lite as model

    from iapp_ai.nlp import core

    assert sorted(core.__all__) == sorted(NAMES)
    for name in NAMES:
        assert hasattr(core, name), name
        if name != "NLPCore":  # the model package's own objects, so its documentation and tests hold here
            assert getattr(core, name) is getattr(model, name), name
    assert issubclass(core.NLPCore, model.NLPCore)


def test_nlpcore_loads_on_first_use():
    code = ("import sys, iapp_ai.nlp; assert 'openthai_nlp_core_lite' not in sys.modules; "
            "from iapp_ai.nlp import NLPCore; assert 'openthai_nlp_core_lite' in sys.modules; "
            "from iapp_ai.nlp import core; assert NLPCore is core.NLPCore")
    subprocess.run([sys.executable, "-c", code], check=True)


def test_extra_words():
    from iapp_ai.nlp import NLPCore

    text = "โรงงานใช้ระบบไอโอทีกับดิจิทัลทวิน"
    want = ["โรงงาน", "ใช้", "ระบบ", "ไอโอที", "กับ", "ดิจิทัลทวิน"]
    assert NLPCore(extra_words=["ไอโอที", "ดิจิทัลทวิน"]).tokenize(text, unit="long") == want
    assert NLPCore(user_words=["ไอโอที", "ดิจิทัลทวิน"]).tokenize(text, unit="long") == want
    with pytest.raises(TypeError):
        NLPCore(extra_words=["ไอโอที"], user_words=["ไอโอที"])


def test_core_outputs():
    from iapp_ai.nlp import core

    text = "นักเรียนอ่านหนังสือในห้องสมุด"
    doc = core.analyze(text)
    assert [(w.id, w.text, w.upos, w.head, w.deprel) for w in doc.sentences[0].words] == [
        (1, "นักเรียน", "NOUN", 2, "nsubj"), (2, "อ่าน", "VERB", 0, "root"), (3, "หนังสือ", "NOUN", 2, "obj"),
        (4, "ใน", "ADP", 5, "case"), (5, "ห้องสมุด", "NOUN", 2, "obl")]
    assert doc.sentences[0].tree == ("(S (NP (NCMN นักเรียน)) (VP (VTRA อ่าน) (NP (NCMN หนังสือ)) "
                                     "(PP (RPRE ใน) (NP (NCMN ห้องสมุด)))))")
    assert core.sent_tokenize("ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพงครั้งหน้าจะลองสั่งเมนูอื่นดู") == [
        "ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพง", "ครั้งหน้าจะลองสั่งเมนูอื่นดู"]
    assert core.word_tokenize("เจ้าหน้าที่การศึกษาเปิดเผยว่า", unit="long") == ["เจ้าหน้าที่", "การศึกษา", "เปิดเผย", "ว่า"]
    assert core.pos_tag(text) == [("นักเรียน", "NOUN"), ("อ่าน", "VERB"), ("หนังสือ", "NOUN"), ("ใน", "ADP"),
                                  ("ห้องสมุด", "NOUN")]
    assert core.ner("กรมอุตุนิยมวิทยาประกาศเตือนฝนตกหนักในจังหวัดเชียงใหม่") == [
        ("กรมอุตุนิยมวิทยา", "ORGANIZATION", 0, 16), ("จังหวัดเชียงใหม่", "LOCATION", 37, 53)]
