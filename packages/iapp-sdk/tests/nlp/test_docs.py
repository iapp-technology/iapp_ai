"""The examples of NLP Core in the iapp-ai documents, as they are written there: the README that PyPI shows for
iapp-ai 2.1.0 and packages/iapp-sdk/docs/nlp.md of github.com/iapp-technology/iapp_ai (main, 2026-12-02).

Run after pip install "iapp-ai[nlp]" and pytest. On 2026-12-02 all passed with iapp-ai 2.1.0 and
openthai2.0-nlp-core-lite 0.2.1 (as published) and with 0.2.2 installed over it: the new heads keep these outputs.
"""

import pytest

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


# ---- every NLP Core task, in the README and docs/nlp.md of iapp-ai 2.1.1
def test_task_sentences():
    text = "ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพงครั้งหน้าจะลองสั่งเมนูอื่นดู"
    assert [(s.text, s.start, s.end) for s in core.sent_spans(text)] == [
        ('ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพง', 0, 35), ('ครั้งหน้าจะลองสั่งเมนูอื่นดู', 35, 63)]


def test_task_clauses():
    text = "ฝนตกหนักทั้งคืนแต่เช้านี้ถนนแห้งแล้ว"
    assert core.clause_tokenize(text) == ['ฝนตกหนักทั้งคืน', 'แต่เช้านี้ถนนแห้งแล้ว']
    assert [(s.text, s.start, s.end) for s in core.clause_spans(text)] == [
        ('ฝนตกหนักทั้งคืน', 0, 15), ('แต่เช้านี้ถนนแห้งแล้ว', 15, 36)]


def test_task_words():
    text = "เจ้าหน้าที่การศึกษาเปิดเผยว่า"
    assert core.word_tokenize(text) == ['เจ้า', 'หน้าที่', 'การ', 'ศึกษา', 'เปิด', 'เผย', 'ว่า']
    assert core.word_tokenize(text, unit="long") == ['เจ้าหน้าที่', 'การศึกษา', 'เปิดเผย', 'ว่า']
    assert core.word_tokenize(text, unit="minimal") == ['เจ้า', 'หน้า', 'ที่', 'การ', 'ศึกษา', 'เปิด', 'เผย', 'ว่า']
    assert core.tokenize("สวัสดี hello", keep_whitespace=False) == ['สวัสดี', 'hello']
    assert core.tokenize_batch(["ฉันกินข้าว", "วันนี้อากาศดี"]) == [
        ['ฉัน', 'กิน', 'ข้าว'], ['วัน', 'นี้', 'อากาศ', 'ดี']]


def test_task_words_nbest():
    got = core.tokenize_nbest("ตากลม", n=3)
    assert [w for w, _ in got] == [['ตากลม'], ['ตา', 'กลม'], ['ตาก', 'ลม']]
    # int8 probabilities differ in the last digits between CPUs and ONNX Runtime versions
    assert [p for _, p in got] == pytest.approx([0.48, 0.35, 0.10], abs=1e-2)


def test_task_pos_tags():
    text = "นักเรียนอ่านหนังสือในห้องสมุด"
    assert core.pos_tag(text, tagset="orchid") == [
        ('นักเรียน', 'NCMN'), ('อ่าน', 'VTRA'), ('หนังสือ', 'NCMN'), ('ใน', 'RPRE'), ('ห้องสมุด', 'NCMN')]
    assert core.pos_tag(["นักเรียน", "อ่าน", "หนังสือ"]) == [
        ('นักเรียน', 'NOUN'), ('อ่าน', 'VERB'), ('หนังสือ', 'NOUN')]


def test_task_named_entities():
    got = [(e.text, e.label, e.start, e.end) for e in core.ner("กรมอุตุนิยมวิทยาประกาศเตือนฝนตกหนักในจังหวัดเชียงใหม่")]
    assert got == [('กรมอุตุนิยมวิทยา', 'ORGANIZATION', 0, 16), ('จังหวัดเชียงใหม่', 'LOCATION', 37, 53)]
    got = core.ner_batch(["นายสมชายไปเชียงใหม่", "ธนาคารแห่งประเทศไทยแถลงข่าววันที่ 5 มกราคม"])
    assert [[(e.text, e.label, e.start, e.end) for e in es] for es in got] == [
        [('นายสมชาย', 'PERSON', 0, 8), ('เชียงใหม่', 'LOCATION', 10, 19)],
        [('ธนาคารแห่งประเทศไทย', 'ORGANIZATION', 0, 19), ('5 มกราคม', 'DATE', 34, 42)]]


def test_task_dependency_trees():
    trees = core.dependency_parse("นักเรียนอ่านหนังสือในห้องสมุด")
    assert [[(w.id, w.text, w.upos, w.xpos, w.head, w.deprel) for w in s] for s in trees] == [[
        (1, 'นักเรียน', 'NOUN', 'NCMN', 2, 'nsubj'), (2, 'อ่าน', 'VERB', 'VTRA', 0, 'root'),
        (3, 'หนังสือ', 'NOUN', 'NCMN', 2, 'obj'), (4, 'ใน', 'ADP', 'RPRE', 5, 'case'),
        (5, 'ห้องสมุด', 'NOUN', 'NCMN', 2, 'obl')]]


def test_task_constituency_trees():
    assert core.constituency_parse("นักเรียนอ่านหนังสือในห้องสมุด") == [
        "(S (NP (NCMN นักเรียน)) (VP (VTRA อ่าน) (NP (NCMN หนังสือ)) (PP (RPRE ใน) (NP (NCMN ห้องสมุด)))))"]
    assert core.word_trees("เจ้าหน้าที่การศึกษาเปิดเผยว่า") == [
        '(NCMN (NCMN เจ้า) (NCMN (NCMN หน้า) (NCMN ที่)))', '(FIXN (FIXN การ) (VINT ศึกษา))',
        '(VTRA (VTRA เปิด) (VINT เผย))', '(JSBR ว่า)']
    assert core.constituency_parse("เจ้าหน้าที่การศึกษาเปิดเผยว่า", inside_words=True) == [
        "(S (NP (NP (NCMN เจ้า) (NCMN (NCMN หน้า) (NCMN ที่))) (NP (FIXN การ) (VINT ศึกษา)))"
        " (VP (VTRA เปิด) (VINT เผย) (JSBR ว่า)))"]


def test_task_conllu():
    assert core.to_conllu(core.dependency_parse("แมวกินปลา")).splitlines()[:5] == [
        "# sent_id = 1", "# text = แมวกินปลา",
        "1\tแมว\t_\tNOUN\tNCMN\t_\t2\tnsubj\t_\tSpaceAfter=No",
        "2\tกิน\t_\tVERB\tVTRA\t_\t0\troot\t_\tSpaceAfter=No",
        "3\tปลา\t_\tNOUN\tNCMN\t_\t2\tobj\t_\t_"]


def test_task_analyze_batch():
    docs = core.analyze_batch(["แมวกินปลา", "ฉันกินข้าว"], tasks=["pos"])
    assert [[(w.text, w.upos) for w in d.words] for d in docs] == [
        [('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')], [('ฉัน', 'PRON'), ('กิน', 'VERB'), ('ข้าว', 'NOUN')]]
    assert core.analyze("แมวกินปลา", tasks=["pos"]).to_dict()["words"][0] == {
        'id': 1, 'text': 'แมว', 'start': 0, 'end': 3, 'upos': 'NOUN', 'xpos': 'NCMN'}


def test_task_nlpcore_pipe():
    nlp = NLPCore(extra_words=["ไอโอที", "ดิจิทัลทวิน"])
    got = [[(w.text, w.upos) for w in doc.words] for doc in nlp.pipe(["แมวกินปลา", "ฉันกินข้าว"], tasks=["pos"])]
    assert got == [[('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')], [('ฉัน', 'PRON'), ('กิน', 'VERB'), ('ข้าว', 'NOUN')]]
