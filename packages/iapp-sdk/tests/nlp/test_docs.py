"""The examples of NLP Core in the iapp-ai documents, as they are written there: the README that PyPI shows for
iapp-ai 2.1.0 and packages/iapp-sdk/docs/nlp.md of github.com/iapp-technology/iapp_ai (main, 2026-12-02).

Run after pip install "iapp-ai[nlp]" and pytest. On 2026-12-02 all passed with iapp-ai 2.1.0 and
openthai2.0-nlp-core-lite 0.2.1 (as published) and with 0.2.2 installed over it: the new heads keep these outputs.
"""

from iapp_ai.nlp import NLPCore, core, normalize, word_tokenize

TEXT = "แมวกินปลาแล้วนอนหลับฝนตกหนักทั้งคืน"


# ---- the README of iapp-ai 2.1.0 on PyPI
def test_readme_word_tokenize():
    assert word_tokenize("แม่น้ำเจ้าพระยาไหลผ่านกรุงเทพ") == ['แม่น้ำ', 'เจ้าพระยา', 'ไหล', 'ผ่าน', 'กรุงเทพ']


def test_readme_normalize():
    assert word_tokenize(normalize("วันนี้ฝนตกหนักมาาาก")) == ['วัน', 'นี้', 'ฝน', 'ตก', 'หนัก', 'มาก']


def test_readme_sent_tokenize():
    assert core.sent_tokenize(TEXT) == ['แมวกินปลาแล้วนอนหลับ', 'ฝนตกหนักทั้งคืน']


def test_readme_clause_tokenize():
    assert core.clause_tokenize(TEXT) == ['แมวกินปลา', 'แล้วนอนหลับ', 'ฝนตกหนักทั้งคืน']


def test_readme_pos_tag():
    assert core.pos_tag("แมวกินปลา") == [('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')]


def test_readme_ner():
    got = [(e.text, e.label, e.start, e.end) for e in core.ner("นายสมชายไปเชียงใหม่")]
    assert got == [('นายสมชาย', 'PERSON', 0, 8), ('เชียงใหม่', 'LOCATION', 10, 19)]


# ---- docs/nlp.md
def test_guide_sent_tokenize():
    assert core.sent_tokenize("ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพงครั้งหน้าจะลองสั่งเมนูอื่นดู") == [
        'ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพง', 'ครั้งหน้าจะลองสั่งเมนูอื่นดู']


def test_guide_analyze_words():
    doc = core.analyze("นักเรียนอ่านหนังสือในห้องสมุด")
    assert [(w.id, w.text, w.upos, w.head, w.deprel) for w in doc.sentences[0].words] == [
        (1, 'นักเรียน', 'NOUN', 2, 'nsubj'), (2, 'อ่าน', 'VERB', 0, 'root'), (3, 'หนังสือ', 'NOUN', 2, 'obj'),
        (4, 'ใน', 'ADP', 5, 'case'), (5, 'ห้องสมุด', 'NOUN', 2, 'obl')]


def test_guide_analyze_tree():
    doc = core.analyze("นักเรียนอ่านหนังสือในห้องสมุด")
    assert str(doc.sentences[0].tree) == \
        "(S (NP (NCMN นักเรียน)) (VP (VTRA อ่าน) (NP (NCMN หนังสือ)) (PP (RPRE ใน) (NP (NCMN ห้องสมุด)))))"


def test_guide_document():
    doc = core.analyze("นักเรียนอ่านหนังสือในห้องสมุด")
    for name in ["words", "sentences", "clauses", "entities", "to_dict", "to_conllu"]:
        assert hasattr(doc, name), name


def test_guide_analyze_tasks():
    doc = core.analyze("นักเรียนอ่านหนังสือในห้องสมุด", tasks=["pos", "ner"])
    assert [w.upos for w in doc.words if w.text.strip()] == ['NOUN', 'VERB', 'NOUN', 'ADP', 'NOUN']


def test_guide_extra_words():
    nlp = NLPCore(extra_words=["ไอโอที", "ดิจิทัลทวิน"])
    got = [t if isinstance(t, str) else t.text for t in nlp.tokenize("โรงงานใช้ระบบไอโอทีกับดิจิทัลทวิน", unit="long")]
    assert got == ['โรงงาน', 'ใช้', 'ระบบ', 'ไอโอที', 'กับ', 'ดิจิทัลทวิน']


def test_guide_pos_tag_batch():
    assert NLPCore().pos_tag_batch(["แมวกินปลา", "ฉันกินข้าว"]) == [
        [('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')], [('ฉัน', 'PRON'), ('กิน', 'VERB'), ('ข้าว', 'NOUN')]]


def test_guide_pipe():
    assert len(list(NLPCore().pipe(["แมวกินปลา", "ฉันกินข้าว"], tasks=["pos"]))) == 2
