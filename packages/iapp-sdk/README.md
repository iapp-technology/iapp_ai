# iApp AI Marketplace Python SDK

Synchronous Python SDK for the [iApp AI Marketplace](https://iapp.co.th) APIs
(Thai OCR, eKYC, face, NLP, speech, and more). Each method is a thin wrapper that
returns the raw `requests.Response`, so you
keep full control over status codes and parsing. It also includes
[offline Thai NLP](#offline-thai-nlp), `iapp_ai.nlp`, which needs no API key.

> Looking to connect an AI assistant (Claude, etc.) to iApp instead of calling
> from code? Use the MCP server: [iapp-mcp](https://pypi.org/project/iapp-mcp/).

## Contents

1. [Installation](#installation)
2. [Usage](#usage)
3. [Available APIs](#available-apis)
4. [Offline Thai NLP](#offline-thai-nlp)
   - [Word segmentation](#word-segmentation)
   - [NLP Core](#nlp-core)
   - [What you get with each install](#what-you-get-with-each-install)
5. [Backward compatibility](#backward-compatibility)
6. [License](#license)

## Installation

```bash
pip install iapp-ai
# also the offline Thai word tokenizer and NLP Core
pip install "iapp-ai[nlp]"
```

Requires Python 3.10 or later; on Python 3.8 and 3.9, pip installs iapp-ai 1.4.0.

## Usage

```python
from iapp_ai import api

client = api("YOUR_API_KEY")

# OCR a Thai national ID card (front)
resp = client.idcard_front("id-card-front.jpg")
print(resp.status_code)
print(resp.json())

# Translate text
resp = client.eng_thai_translate("Hello, world")
print(resp.json())

# Speech-to-text
resp = client.thai_asr_api("audio.mp3")
print(resp.json())
```

Get an API key at [iapp.co.th](https://iapp.co.th) → **API Keys** → **Create New API Key**.

> Note: `thai_thaitts_kaitom`, `thai_thaitts_cee` and `img_bg_removal_file`
> write their output into a relative `media/` directory (legacy behavior; run
> from a directory that has a `media/` folder).

## Available APIs

| Category | Examples |
|---|---|
| eKYC | Thai ID card, passport, driver license and bank book OCR, face verification, face liveness |
| Document OCR | Thai documents to text, layout or DOCX, receipts, 50 ทวิ tax certificates, resumes |
| Thai NLP | Translation (28 languages), summarization, sentiment, toxicity, Thai QA |
| LLMs | Chinda Thai LLM, DeepSeek, Thanoy Thai legal AI |
| Speech | Thai speech-to-text with speaker labels, Thai text-to-speech, voice cloning |
| Image and video | Image generation, background removal, video generation |
| Smart city and data | License plates, water and power meters, route optimization, Thai holidays |

## Offline Thai NLP

`iapp_ai.nlp` runs on your own machine: no API key, no network calls and no
iApp credits.

```bash
pip install "iapp-ai[nlp]"
```

### Word segmentation

Thai word segmentation with the OpenThai2.0-LATTE-WordSeg-Lite model.

```python
from iapp_ai.nlp import normalize, word_tokenize

word_tokenize("แม่น้ำเจ้าพระยาไหลผ่านกรุงเทพ")
# ['แม่น้ำ', 'เจ้าพระยา', 'ไหล', 'ผ่าน', 'กรุงเทพ']

# normalize fixes typing errors such as a repeated vowel
word_tokenize(normalize("วันนี้ฝนตกหนักมาาาก"))
# ['วัน', 'นี้', 'ฝน', 'ตก', 'หนัก', 'มาก']
```

<details>
<summary>All word segmentation functions</summary>

| Function | What it does |
|---|---|
| `word_tokenize` | Words as a list of strings |
| `tokenize` | Words with their `start` and `end` offsets |
| `word_tokenize_nbest` | The most likely ways to split an ambiguous text |
| `Tokenizer` | One tokenizer with its options, with batch methods |
| `normalize` | Fixes common Thai typing errors |
| `iapp-tokenize` | The command line |

</details>

### NLP Core

Sentences, clauses, POS tags, named entities and parse trees with the
OpenThai2.0-NLP-Core-Lite model.

```python
from iapp_ai.nlp import core

text = "แมวกินปลาแล้วนอนหลับฝนตกหนักทั้งคืน"

core.sent_tokenize(text)
# ['แมวกินปลาแล้วนอนหลับ', 'ฝนตกหนักทั้งคืน']
core.clause_tokenize(text)
# ['แมวกินปลา', 'แล้วนอนหลับ', 'ฝนตกหนักทั้งคืน']
core.pos_tag("แมวกินปลา")
# [('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')]
core.ner("นายสมชายไปเชียงใหม่")
# [Entity(text='นายสมชาย', label='PERSON', start=0, end=8),
#  Entity(text='เชียงใหม่', label='LOCATION', start=10, end=19)]
```

<details>
<summary>All NLP Core functions</summary>

| Task | Functions in `iapp_ai.nlp.core` |
|---|---|
| Sentences | `sent_tokenize`, `sent_spans` |
| Clauses | `clause_tokenize`, `clause_spans` |
| Words | `word_tokenize`, `tokenize`, `tokenize_batch`, `tokenize_nbest` |
| POS tags | `pos_tag` |
| Named entities | `ner`, `ner_batch` |
| Dependency trees | `dependency_parse` |
| Constituency trees | `constituency_parse`, `word_trees` |
| CoNLL-U output | `to_conllu` |
| Every task in one call | `analyze`, `analyze_batch` |

The class `NLPCore` has the same functions as methods, with a batch method for
each task.

</details>

<details>
<summary>Every NLP Core task, with examples</summary>

**Sentences:** `sent_tokenize`, `sent_spans`

```python
text = "ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพงครั้งหน้าจะลองสั่งเมนูอื่นดู"
core.sent_tokenize(text)
# ['ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพง', 'ครั้งหน้าจะลองสั่งเมนูอื่นดู']
core.sent_spans(text)
# [Span(text='ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพง', start=0, end=35),
#  Span(text='ครั้งหน้าจะลองสั่งเมนูอื่นดู', start=35, end=63)]
```

**Clauses:** `clause_tokenize`, `clause_spans`

```python
text = "ฝนตกหนักทั้งคืนแต่เช้านี้ถนนแห้งแล้ว"
core.clause_tokenize(text)
# ['ฝนตกหนักทั้งคืน', 'แต่เช้านี้ถนนแห้งแล้ว']
core.clause_spans(text)
# [Span(text='ฝนตกหนักทั้งคืน', start=0, end=15),
#  Span(text='แต่เช้านี้ถนนแห้งแล้ว', start=15, end=36)]
```

**Words:** `word_tokenize`, `tokenize`, `tokenize_batch`, `tokenize_nbest`

```python
text = "เจ้าหน้าที่การศึกษาเปิดเผยว่า"
core.word_tokenize(text)
# ['เจ้า', 'หน้าที่', 'การ', 'ศึกษา', 'เปิด', 'เผย', 'ว่า']
core.word_tokenize(text, unit="long")
# ['เจ้าหน้าที่', 'การศึกษา', 'เปิดเผย', 'ว่า']
core.word_tokenize(text, unit="minimal")
# ['เจ้า', 'หน้า', 'ที่', 'การ', 'ศึกษา', 'เปิด', 'เผย', 'ว่า']
core.tokenize("สวัสดี hello", keep_whitespace=False)
# ['สวัสดี', 'hello']
core.tokenize_batch(["ฉันกินข้าว", "วันนี้อากาศดี"])
# [['ฉัน', 'กิน', 'ข้าว'], ['วัน', 'นี้', 'อากาศ', 'ดี']]
for words, p in core.tokenize_nbest("ตากลม", n=3):
    print(words, round(p, 2))
# ['ตากลม'] 0.48
# ['ตา', 'กลม'] 0.35
# ['ตาก', 'ลม'] 0.1
```

**POS tags:** `pos_tag`

```python
core.pos_tag("นักเรียนอ่านหนังสือในห้องสมุด")
# [('นักเรียน', 'NOUN'), ('อ่าน', 'VERB'), ('หนังสือ', 'NOUN'), ('ใน', 'ADP'), ('ห้องสมุด', 'NOUN')]
core.pos_tag("นักเรียนอ่านหนังสือในห้องสมุด", tagset="orchid")
# [('นักเรียน', 'NCMN'), ('อ่าน', 'VTRA'), ('หนังสือ', 'NCMN'), ('ใน', 'RPRE'), ('ห้องสมุด', 'NCMN')]
core.pos_tag(["นักเรียน", "อ่าน", "หนังสือ"])
# [('นักเรียน', 'NOUN'), ('อ่าน', 'VERB'), ('หนังสือ', 'NOUN')]
```

**Named entities:** `ner`, `ner_batch`

```python
core.ner("กรมอุตุนิยมวิทยาประกาศเตือนฝนตกหนักในจังหวัดเชียงใหม่")
# [Entity(text='กรมอุตุนิยมวิทยา', label='ORGANIZATION', start=0, end=16),
#  Entity(text='จังหวัดเชียงใหม่', label='LOCATION', start=37, end=53)]
core.ner_batch(["นายสมชายไปเชียงใหม่", "ธนาคารแห่งประเทศไทยแถลงข่าววันที่ 5 มกราคม"])
# [[Entity(text='นายสมชาย', label='PERSON', start=0, end=8),
#   Entity(text='เชียงใหม่', label='LOCATION', start=10, end=19)],
#  [Entity(text='ธนาคารแห่งประเทศไทย', label='ORGANIZATION', start=0, end=19),
#   Entity(text='5 มกราคม', label='DATE', start=34, end=42)]]
```

**Dependency trees:** `dependency_parse`

```python
for sentence in core.dependency_parse("นักเรียนอ่านหนังสือในห้องสมุด"):
    for w in sentence:
        print(w.id, w.text, w.upos, w.xpos, w.head, w.deprel)
# 1 นักเรียน NOUN NCMN 2 nsubj
# 2 อ่าน VERB VTRA 0 root
# 3 หนังสือ NOUN NCMN 2 obj
# 4 ใน ADP RPRE 5 case
# 5 ห้องสมุด NOUN NCMN 2 obl
```

**Constituency trees:** `constituency_parse`, `word_trees`

```python
core.constituency_parse("นักเรียนอ่านหนังสือในห้องสมุด")
# ['(S (NP (NCMN นักเรียน)) (VP (VTRA อ่าน) (NP (NCMN หนังสือ)) (PP (RPRE ใน) (NP (NCMN ห้องสมุด)))))']
core.constituency_parse("เจ้าหน้าที่การศึกษาเปิดเผยว่า", inside_words=True)
# ['(S (NP (NP (NCMN เจ้า) (NCMN (NCMN หน้า) (NCMN ที่))) (NP (FIXN การ) (VINT ศึกษา)))
#     (VP (VTRA เปิด) (VINT เผย) (JSBR ว่า)))']
core.word_trees("เจ้าหน้าที่การศึกษาเปิดเผยว่า")
# ['(NCMN (NCMN เจ้า) (NCMN (NCMN หน้า) (NCMN ที่)))', '(FIXN (FIXN การ) (VINT ศึกษา))',
#  '(VTRA (VTRA เปิด) (VINT เผย))', '(JSBR ว่า)']
```

**CoNLL-U output:** `to_conllu`

```python
print(core.to_conllu(core.dependency_parse("แมวกินปลา")))
# # sent_id = 1
# # text = แมวกินปลา
# 1	แมว	_	NOUN	NCMN	_	2	nsubj	_	SpaceAfter=No
# 2	กิน	_	VERB	VTRA	_	0	root	_	SpaceAfter=No
# 3	ปลา	_	NOUN	NCMN	_	2	obj	_	_
```

**Every task in one call:** `analyze`, `analyze_batch`

```python
doc = core.analyze("นักเรียนอ่านหนังสือในห้องสมุด")
doc.sentences[0].tree
# (S (NP (NCMN นักเรียน)) (VP (VTRA อ่าน) (NP (NCMN หนังสือ)) (PP (RPRE ใน) (NP (NCMN ห้องสมุด)))))
docs = core.analyze_batch(["แมวกินปลา", "ฉันกินข้าว"], tasks=["pos"])
[[(w.text, w.upos) for w in d.words] for d in docs]
# [[('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')], [('ฉัน', 'PRON'), ('กิน', 'VERB'), ('ข้าว', 'NOUN')]]
core.analyze("แมวกินปลา", tasks=["pos"]).to_dict()["words"][0]
# {'id': 1, 'text': 'แมว', 'start': 0, 'end': 3, 'upos': 'NOUN', 'xpos': 'NCMN'}
```

A `Document` has `.words`, `.sentences`, `.clauses` and `.entities`, and
`.to_dict()` and `.to_conllu()`.

**The NLPCore class:** `NLPCore`

```python
from iapp_ai.nlp import NLPCore

nlp = NLPCore(extra_words=["ไอโอที", "ดิจิทัลทวิน"])
nlp.tokenize("โรงงานใช้ระบบไอโอทีกับดิจิทัลทวิน", unit="long")
# ['โรงงาน', 'ใช้', 'ระบบ', 'ไอโอที', 'กับ', 'ดิจิทัลทวิน']
for doc in nlp.pipe(["แมวกินปลา", "ฉันกินข้าว"], tasks=["pos"]):
    print([(w.text, w.upos) for w in doc.words])
# [('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')]
# [('ฉัน', 'PRON'), ('กิน', 'VERB'), ('ข้าว', 'NOUN')]
```

`NLPCore` has the same functions as methods, with a batch method for each
task. `extra_words` are hints the model reads, and `pipe` reads a large file in
batches.

</details>

### What you get with each install

| Install | What works |
|---|---|
| `pip install iapp-ai` | Text normalization, Thai numbers and dates, word lists and the province tagger |
| `pip install "iapp-ai[nlp]"` | All of the above, plus word segmentation and NLP Core |

More in the [Thai NLP guide](https://github.com/iapp-technology/iapp_ai/blob/main/packages/iapp-sdk/docs/nlp.md).

> Note: `iapp_ai.nlp` replaces the `iapp-nlp` package. Install `iapp-ai[nlp]`
> and import from `iapp_ai.nlp` in place of `iapp_nlp`.

## Backward compatibility

<details>
<summary>What stays the same for code written for earlier releases</summary>

This SDK is a **drop-in** for previous `iapp_ai` releases. Existing code keeps
working without edits. These stay the same:

- the import path and the class: `from iapp_ai import api`
- method names and signatures
- target endpoints
- the raw `requests.Response` that each method returns

> Note: the HTTP transport now comes from the shared
> [iapp-core](https://pypi.org/project/iapp-core/) package, which pip installs as
> a dependency.

</details>

## License

MIT © iApp Technology Co., Ltd.

`iapp_ai.nlp` includes code under the Apache License 2.0 and model files under
CC BY-SA 4.0 (commercial use allowed), so the package as a whole is
`MIT AND Apache-2.0 AND CC-BY-SA-4.0 AND Unicode-DFS-2016`; see the
[license section of the Thai NLP guide](https://github.com/iapp-technology/iapp_ai/blob/main/packages/iapp-sdk/docs/nlp.md#license).
