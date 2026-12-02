# iapp_ai.nlp

Thai word segmentation, NLP Core (sentences, POS tags, named entities and
parse trees) and text utilities for Python, part of [iapp-ai](../README.md) by
[iApp Technology](https://iapp.co.th). Runs offline on the CPU and needs no
API key.

## Installation

```bash
pip install "iapp-ai[nlp]"
```

Requires Python 3.10 or later. The models and their dictionaries come in the
packages that pip installs, so nothing is downloaded at run time.

| Install | What works |
|---|---|
| `pip install iapp-ai` | Text normalization, Thai numbers and dates, word lists and the province tagger |
| `pip install "iapp-ai[nlp]"` | All of the above, plus the word tokenizers, the `iapp-tokenize` command and [NLP Core](#nlp-core) |

Without the extra, the word tokenizers and NLP Core raise an `ImportError` that
says to install it.

### Moving from iapp-nlp

`iapp_ai.nlp` replaces the `iapp-nlp` package, which gets no more releases.
Install `iapp-ai[nlp]` in place of `iapp-nlp`, and import from `iapp_ai.nlp` in
place of `iapp_nlp`; the functions, their options and the `iapp-tokenize`
command are the same. `iapp_nlp.__version__` is now `iapp_ai.__version__`.

## Usage

```python
from iapp_ai.nlp import word_tokenize, tokenize

word_tokenize("แม่น้ำเจ้าพระยาไหลผ่านกรุงเทพ")
# ['แม่น้ำ', 'เจ้าพระยา', 'ไหล', 'ผ่าน', 'กรุงเทพ']

tokenize("สวัสดี hello")
# [Token(text='สวัสดี', start=0, end=6), Token(text=' ', start=6, end=7), Token(text='hello', start=7, end=12)]
```

`tokenize` returns each word with its `start`/`end` offset in the input, so
`text[token.start:token.end] == token.text`.

[NLP Core](#nlp-core) adds sentences, POS tags and more:

```python
from iapp_ai.nlp import core

core.sent_tokenize("ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพงครั้งหน้าจะลองสั่งเมนูอื่นดู")
# ['ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพง', 'ครั้งหน้าจะลองสั่งเมนูอื่นดู']
core.pos_tag("แมวกินปลา")
# [('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')]
```

## Features

- Word segmentation with the OpenThai2.0-LATTE-WordSeg-Lite model, at three
  levels of granularity ([Units](#units))
- Token offsets, batch processing and user word lists
- Alternative segmentations of ambiguous text ([Several readings](#several-readings))
- Sentences, clauses, POS tags, named entities and dependency and constituency
  trees with the OpenThai2.0-NLP-Core-Lite model ([NLP Core](#nlp-core))
- Normalization of common Thai typing errors ([Normalize](#normalize))
- Thai stopwords, province names and a province tagger
- Thai number and currency reading, and Thai/Arabic digit conversion
- Thai date parsing and formatting with Buddhist Era years
- A command-line tool, `iapp-tokenize`

## Benchmark

Word-level F1 averaged over seven Thai test sets, and throughput on one CPU
thread, as reported by the model's authors.

| Tokenizer | F1 | Characters/s |
|---|---|---|
| OpenThai2.0-LATTE-WordSeg-Lite (iApp) | 85.6 | 105K |
| SEFR CUT | 84.5 | 1.9K |
| DeepCut | 84.5 | 2.6K |
| AttaCut-SC | 84.0 | 78K |
| newmm (PyThaiNLP) | 70.9 | 937K |

## Options

| Option | Default | What it does |
|---|---|---|
| `keep_whitespace` | `True` | Each whitespace character is a token of its own. `False` drops spaces; tabs, new lines and zero-width spaces stay. |
| `join_broken_num` | `True` | Rejoins numbers like `4.1`, `19:32`, `1,234.5` and `127.0.0.1` (Thai digits too) into one token. |
| `unit` | `"short"` | How finely to split: `"long"`, `"short"` or `"minimal"` (see [Units](#units)). |
| `extra_words` | `None` | Words for the model to look out for, such as names (see [Your own words](#your-own-words)). |

```python
word_tokenize("วันนี้ อากาศดีมาก", keep_whitespace=False)
# ['วัน', 'นี้', 'อากาศ', 'ดี', 'มาก']

word_tokenize("ข้อ 4.1 ระบุว่า")
# ['ข้อ', ' ', '4.1', ' ', 'ระบุ', 'ว่า']
word_tokenize("ข้อ 4.1 ระบุว่า", join_broken_num=False)
# ['ข้อ', ' ', '4', '.', '1', ' ', 'ระบุ', 'ว่า']
```

A run of Latin letters or of digits, Thai digits too, is never split, but a
letter run and a digit run can be: `iPhone15` gives `iPhone` `15`.

## Units

Thai has no single rule for what a word is, so the model gives three units,
from coarse to fine: `long` keeps compounds whole, `short` gives words, and
`minimal` splits words into their smallest meaningful parts.

| `unit` | เจ้าหน้าที่การศึกษาเปิดเผยว่า |
|---|---|
| `"long"` | เจ้าหน้าที่ \| การศึกษา \| เปิดเผย \| ว่า |
| `"short"` (default) | เจ้า \| หน้าที่ \| การ \| ศึกษา \| เปิด \| เผย \| ว่า |
| `"minimal"` | เจ้า \| หน้า \| ที่ \| การ \| ศึกษา \| เปิด \| เผย \| ว่า |

```python
word_tokenize("เจ้าหน้าที่การศึกษาเปิดเผยว่า", unit="long")
# ['เจ้าหน้าที่', 'การศึกษา', 'เปิดเผย', 'ว่า']
```

## Your own words

Names and new words can come out in pieces. `extra_words` adds them to the
model's dictionary:

```python
word_tokenize("ไอแอพพ์เทคโนโลยีอยู่ที่กรุงเทพ")
# ['ไอแอพพ์', 'เทคโนโลยี', 'อยู่', 'ที่', 'กรุงเทพ']
word_tokenize("ไอแอพพ์เทคโนโลยีอยู่ที่กรุงเทพ", extra_words=["ไอแอพพ์เทคโนโลยี"])
# ['ไอแอพพ์เทคโนโลยี', 'อยู่', 'ที่', 'กรุงเทพ']
```

- The words are hints, not rules: the model weighs them against the text around
  them and can still split them. `unit="long"` keeps them whole most often.
- Words with spaces, or shorter than 2 or longer than 16 characters, are left
  out with a `UserWarning`.
- Each distinct set of words loads the model again, which takes about 0.1
  seconds and 10 MB that stays in memory until the process ends. Keep to a few
  fixed word sets rather than building new ones per request.
- `iapp_ai.nlp.corpus.thai_words()` returns a list of 62,106 Thai words.
  The model does not use it.

## Many texts at once

`Tokenizer` loads the model when you make it, so a server can load it at
start-up. Its batch methods split many texts in one call, which is faster than
one call per text.

```python
from iapp_ai.nlp import Tokenizer

# Tokenizer also takes unit= and extra_words=
tokenizer = Tokenizer()
tokenizer.word_tokenize_batch(["ฉันกินข้าวที่บ้าน", "วันนี้อากาศดีมาก"])
# [['ฉัน', 'กิน', 'ข้าว', 'ที่', 'บ้าน'], ['วัน', 'นี้', 'อากาศ', 'ดี', 'มาก']]
```

`tokenize_batch` gives the tokens with their offsets, and `tokenize` and
`word_tokenize` work as the functions of the same name. One tokenizer can serve
many threads at once. About 1% of texts can come out slightly differently in a
batch than alone (see [How it works](#how-it-works)).

## Several readings

Some phrases can be read in more than one way. `word_tokenize_nbest` gives the
`n` most likely splits of a short text, best first, each with its probability.

```python
from iapp_ai.nlp import word_tokenize_nbest

for words, probability in word_tokenize_nbest("ตากลม", 3):
    print(words, round(probability, 2))
# ['ตา', 'กลม'] 0.42
# ['ตากลม'] 0.41
# ['ตาก', 'ลม'] 0.08
```

- The first reading is always `word_tokenize(text)`. The right reading is often
  in the list but not always first.
- It takes `keep_whitespace`, `unit` and `extra_words` as `word_tokenize` does,
  and `Tokenizer` has a `word_tokenize_nbest` method too.
- Formatted numbers are rejoined, so readings that differ only inside a number
  such as `12:30` count once and fewer than `n` can come back.
- The probabilities rank the readings; they are not calibrated.
- Texts of up to 10,000 characters (whitespace not counted) and `n` from 1 to
  100, else `ValueError`.

## NLP Core

NLP Core is a second model, OpenThai2.0-NLP-Core-Lite, for sentences, clauses,
words, POS tags, named entities and dependency and constituency trees. It comes
as its own module, `iapp_ai.nlp.core`, and the class `NLPCore`. The word
tokenizers above do not use it and keep their output.

```python
from iapp_ai.nlp import core
```

| Task | Functions in `iapp_ai.nlp.core` |
|---|---|
| [Sentences](#sentences) | `sent_tokenize`, `sent_spans` |
| [Clauses](#clauses) | `clause_tokenize`, `clause_spans` |
| [Words](#words) | `word_tokenize`, `tokenize`, `tokenize_batch`, `tokenize_nbest` |
| [POS tags](#pos-tags) | `pos_tag` |
| [Named entities](#named-entities) | `ner`, `ner_batch` |
| [Dependency trees](#dependency-trees) | `dependency_parse` |
| [Constituency trees](#constituency-trees) | `constituency_parse`, `word_trees` |
| [CoNLL-U output](#conll-u-output) | `to_conllu` |
| [Every task in one call](#every-task-at-once) | `analyze`, `analyze_batch` |

### Sentences

```python
text = "ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพงครั้งหน้าจะลองสั่งเมนูอื่นดู"

core.sent_tokenize(text)
# ['ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพง', 'ครั้งหน้าจะลองสั่งเมนูอื่นดู']
core.sent_spans(text)
# [Span(text='ร้านนี้อาหารอร่อยแต่ราคาค่อนข้างแพง', start=0, end=35),
#  Span(text='ครั้งหน้าจะลองสั่งเมนูอื่นดู', start=35, end=63)]
```

A line break always ends a sentence.

### Clauses

```python
text = "ฝนตกหนักทั้งคืนแต่เช้านี้ถนนแห้งแล้ว"

core.clause_tokenize(text)
# ['ฝนตกหนักทั้งคืน', 'แต่เช้านี้ถนนแห้งแล้ว']
core.clause_spans(text)
# [Span(text='ฝนตกหนักทั้งคืน', start=0, end=15),
#  Span(text='แต่เช้านี้ถนนแห้งแล้ว', start=15, end=36)]
```

A clause never crosses a sentence boundary.

### Words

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

- `unit` is `"short"` (the default), `"long"` or `"minimal"`, as for the
  [word tokenizers](#units).
- These are the words that NLP Core's tags and trees use. They differ from
  `iapp_ai.nlp.word_tokenize` on about 1.7% of tokens (unit `short`, on the
  authors' development text).

### POS tags

```python
core.pos_tag("นักเรียนอ่านหนังสือในห้องสมุด")
# [('นักเรียน', 'NOUN'), ('อ่าน', 'VERB'), ('หนังสือ', 'NOUN'), ('ใน', 'ADP'), ('ห้องสมุด', 'NOUN')]
core.pos_tag("นักเรียนอ่านหนังสือในห้องสมุด", tagset="orchid")
# [('นักเรียน', 'NCMN'), ('อ่าน', 'VTRA'), ('หนังสือ', 'NCMN'), ('ใน', 'RPRE'), ('ห้องสมุด', 'NCMN')]
core.pos_tag(["นักเรียน", "อ่าน", "หนังสือ"])
# [('นักเรียน', 'NOUN'), ('อ่าน', 'VERB'), ('หนังสือ', 'NOUN')]
```

- `tagset="ud"` (the default) gives the 17 Universal Dependencies tags,
  `tagset="orchid"` 37 tags based on ORCHID.
- A list of words is tagged as given, without cutting it again. A text also
  takes `unit=`.

### Named entities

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

`label` is one of the 16 entity types of ThaiNER, such as `PERSON`,
`ORGANIZATION`, `LOCATION`, `DATE`, `TIME` and `MONEY`. `start` and `end` are
character offsets in the text.

### Dependency trees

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

It gives one list of `Word` a sentence. `head` is the `id` of the word it
depends on, `0` for the root, and `deprel` the Universal Dependencies relation.
A `Word` also has `start` and `end`.

### Constituency trees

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

- `constituency_parse` gives one Penn-style tree a sentence.
  `inside_words=True` also opens each word down to its smallest parts.
- `word_trees` gives one tree a long word, showing its parts.
- In the trees inside words, `labels="phrase"` gives phrase labels such as
  `NP` and `VP` in place of the tags.

### CoNLL-U output

```python
trees = core.dependency_parse("แมวกินปลา")
print(core.to_conllu(trees))
# # sent_id = 1
# # text = แมวกินปลา
# 1	แมว	_	NOUN	NCMN	_	2	nsubj	_	SpaceAfter=No
# 2	กิน	_	VERB	VTRA	_	0	root	_	SpaceAfter=No
# 3	ปลา	_	NOUN	NCMN	_	2	obj	_	_
```

`to_conllu` also takes a `Document`, the same as `doc.to_conllu()`.

### Every task at once

`analyze` runs every task and returns one `Document`:

```python
doc = core.analyze("นักเรียนอ่านหนังสือในห้องสมุด")
for w in doc.sentences[0].words:
    print(w.id, w.text, w.upos, w.head, w.deprel)
# 1 นักเรียน NOUN 2 nsubj
# 2 อ่าน VERB 0 root
# 3 หนังสือ NOUN 2 obj
# 4 ใน ADP 5 case
# 5 ห้องสมุด NOUN 2 obl
doc.sentences[0].tree
# (S (NP (NCMN นักเรียน)) (VP (VTRA อ่าน) (NP (NCMN หนังสือ)) (PP (RPRE ใน) (NP (NCMN ห้องสมุด)))))

docs = core.analyze_batch(["แมวกินปลา", "ฉันกินข้าว"], tasks=["pos"])
[[(w.text, w.upos) for w in d.words] for d in docs]
# [[('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')], [('ฉัน', 'PRON'), ('กิน', 'VERB'), ('ข้าว', 'NOUN')]]

core.analyze("แมวกินปลา", tasks=["pos"]).to_dict()["words"][0]
# {'id': 1, 'text': 'แมว', 'start': 0, 'end': 3, 'upos': 'NOUN', 'xpos': 'NCMN'}
```

- A `Document` has `.words`, `.sentences` (each with its `.words` and
  `.tree`), `.clauses` and `.entities`, and `.to_dict()` and `.to_conllu()`.
- `tasks=["pos", "ner"]` runs only those parts of the model. It takes
  `"sentences"`, `"clauses"`, `"words"`, `"pos"`, `"ner"`, `"dependency"` and
  `"constituency"`; `None`, the default, runs them all.

### The NLPCore class

`NLPCore` holds its options and serves many texts. It has every function above
as a method, with a batch method for each task:

```python
from iapp_ai.nlp import NLPCore

# also takes threads=1 and max_sentence_words=300
nlp = NLPCore(extra_words=["ไอโอที", "ดิจิทัลทวิน"])
nlp.tokenize("โรงงานใช้ระบบไอโอทีกับดิจิทัลทวิน", unit="long")
# ['โรงงาน', 'ใช้', 'ระบบ', 'ไอโอที', 'กับ', 'ดิจิทัลทวิน']
nlp.pos_tag_batch(["แมวกินปลา", "ฉันกินข้าว"])
# [[('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')], [('ฉัน', 'PRON'), ('กิน', 'VERB'), ('ข้าว', 'NOUN')]]

for doc in nlp.pipe(["แมวกินปลา", "ฉันกินข้าว"], tasks=["pos"]):
    print([(w.text, w.upos) for w in doc.words])
# [('แมว', 'NOUN'), ('กิน', 'VERB'), ('ปลา', 'NOUN')]
# [('ฉัน', 'PRON'), ('กิน', 'VERB'), ('ข้าว', 'NOUN')]
```

`extra_words` are hints the model reads, as in `Tokenizer`. `pipe` reads a
large file in batches, such as the lines of an open file.

### Notes

- `import iapp_ai.nlp` does not load NLP Core; it loads on the first use of
  `iapp_ai.nlp.core` or `NLPCore`.
- The model package also installs the command `openthai-nlp-core-lite`
  (`--task`, `--format text|json|conllu`).

## Normalize

`normalize` fixes common Thai typing errors before you tokenize: repeated or
misordered vowels and tone marks, spaces before a mark, zero-width characters
and duplicate spaces.

```python
from iapp_ai.nlp import normalize

# two Sara E
normalize("เเปลก")
# 'แปลก'

# a repeated tone mark
normalize("แล้้ว")
# 'แล้ว'

# a space before a vowel
normalize("พ ุ่มดอกไม้")
# 'พุ่มดอกไม้'
```

It also trims spaces at both ends and collapses blank lines. Letters are never
changed, so a misspelled word stays misspelled.

## Stopwords and provinces

`iapp_ai.nlp.corpus` has two word lists, and `iapp_ai.nlp.tag.tag_provinces` marks the
words that are province names.

```python
from iapp_ai.nlp import word_tokenize
from iapp_ai.nlp.corpus import provinces, thai_stopwords
from iapp_ai.nlp.tag import tag_provinces

words = word_tokenize("ผมไปเชียงใหม่กับกรุงเทพมหานคร", keep_whitespace=False)
[w for w in words if w not in thai_stopwords()]
# ['ผม', 'เชียงใหม่', 'กรุงเทพมหานคร']
tag_provinces(words)
# [('ผม', 'O'), ('ไป', 'O'), ('เชียงใหม่', 'B-LOCATION'), ('กับ', 'O'), ('กรุงเทพมหานคร', 'B-LOCATION')]
len(provinces())
# 77
```

`provinces(details=True)` also gives each province's abbreviation and English
name. Names are matched exactly, so `กทม` and `Bangkok` are not tagged.

## Numbers and digits

`iapp_ai.nlp.util` reads numbers and amounts of money aloud in Thai, and converts
between Thai and Arabic digits. This helps prepare text for text-to-speech, or
clean up digits read by OCR.

```python
from iapp_ai.nlp.util import (
    arabic_digit_to_thai_digit,
    bahttext,
    digit_to_text,
    num_to_thaiword,
    thai_digit_to_arabic_digit,
)

bahttext(150.50)
# 'หนึ่งร้อยห้าสิบบาทห้าสิบสตางค์'
num_to_thaiword(2569)
# 'สองพันห้าร้อยหกสิบเก้า'
digit_to_text("โทร 0812345678")
# 'โทร ศูนย์แปดหนึ่งสองสามสี่ห้าหกเจ็ดแปด'
thai_digit_to_arabic_digit("ยอด ๑๒,๕๐๐.๕๐ บาท")
# 'ยอด 12,500.50 บาท'
arabic_digit_to_thai_digit("พ.ศ. 2569")
# 'พ.ศ. ๒๕๖๙'
```

`num_to_thaiword_float` reads decimals digit by digit (`3.14` → `สามจุดหนึ่งสี่`), and
`text_to_arabic_digit` / `text_to_thai_digit` turn one Thai digit word into a
digit (`"เก้า"` → `"9"`).

## Thai dates

`iapp_ai.nlp.util` converts Buddhist Era years and reads and writes dates with Thai
month and weekday names.

```python
from datetime import datetime
from iapp_ai.nlp.util import convert_years, thai_strftime, thai_strptime, thaiword_to_date

convert_years("2569", src="be", target="ad")
# '2026'
thai_strptime("15 ก.ค. 2565", "%d %B %Y")
# datetime.datetime(2022, 7, 15, 0, 0, tzinfo=zoneinfo.ZoneInfo(key='Asia/Bangkok'))
thai_strftime(datetime(2026, 10, 30), "%A %d %B %Y")
# 'วันศุกร์ 30 ตุลาคม 2569'
thai_strftime(datetime(2026, 10, 30), "%a %-d %b %y")
# 'ศ 30 ต.ค. 69'
thaiword_to_date("พรุ่งนี้", datetime(2026, 10, 30))
# datetime.datetime(2026, 10, 31, 0, 0)
```

`reign_year_to_ad` and `now_reign_year` convert reign years. The Thai time zone
comes from the `tzdata` package, which `pip install iapp-ai` installs, so it also
works on systems without a time zone database such as Windows or slim containers.

## Command line

```bash
iapp-tokenize "Hello, world! สวัสดีครับ ยินดีต้อนรับ"
# Hello | , | world | ! | สวัสดี | ครับ | ยินดี | ต้อนรับ
iapp-tokenize --unit long "เจ้าหน้าที่การศึกษาเปิดเผยว่า"
# เจ้าหน้าที่ | การศึกษา | เปิดเผย | ว่า
```

Without text, `iapp-tokenize` reads standard input.

## How it works

Words are found by OpenThai2.0-LATTE-WordSeg-Lite, a model from OpenThai and
iApp Technology with 1.17 million parameters and a dictionary of 177,385 words.
For each character it reads the dictionary words around it and decides whether
a word starts there, for all three units at once. The model is a compact
neural network distilled from larger LATTE models (XLM-RoBERTa large with
lattice attention). Because it does not rely on the dictionary alone, it can
also segment words that the dictionary does not contain.

- It runs on the CPU with [ONNX Runtime](https://onnxruntime.ai) and NumPy,
  which the `nlp` extra installs. The model (3 MB) and its dictionary (0.8 MB)
  are in the package.
- The model loads on first use, in about 0.2 seconds, and a process that uses
  it takes up to about 140 MB of memory.
- On one CPU thread it splits about 60,000 characters per second one text at a
  time, and about 100,000 with the batch methods. For more, run several
  processes rather than more threads.
- The model's int8 scales are worked out per batch, so 0.4 to 1.3% of lines can
  come out slightly differently in a batch than alone.
- It is built for Thai: other scripts pass through.

## Notes

- Requires Python 3.10 or later. `pip install iapp-ai` also installs `tzdata`
  (for the Thai time zone), and the `nlp` extra adds NumPy, ONNX Runtime and
  `openthai2.0-nlp-core-lite`.
- ONNX Runtime has wheels for Linux (x86-64 and ARM64, glibc), macOS and
  Windows, so pip cannot install the `nlp` extra on Alpine Linux and other
  musl-based systems, or on 32-bit Linux; the rest of `iapp_ai.nlp` works
  there. Intel Macs and Python 3.10 get ONNX Runtime 1.23, its last release for
  them.
- Everything runs locally: `iapp_ai.nlp` makes no network calls and uses no
  iApp credits. The NLP methods of the SDK's `api`, such as
  `sentiment_analysis`, are a different thing: they call iApp's servers and
  need an API key.

## Related packages

- [The rest of iapp-ai](../README.md): Python SDK for the iApp AI Marketplace
  APIs (OCR, eKYC, speech, LLMs)
- [iapp-mcp](https://pypi.org/project/iapp-mcp/): MCP server that connects AI
  assistants to the same APIs

## Support

- Documentation: [iapp.co.th/docs/intro](https://iapp.co.th/docs/intro)
- Email: support@iapp.co.th

## License

MIT © iApp Technology Co., Ltd. (see [LICENSE](../LICENSE)).

Some parts of `iapp_ai.nlp` carry their own licenses, so the iapp-ai package as
a whole is `MIT AND Apache-2.0 AND CC-BY-SA-4.0 AND Unicode-DFS-2016`:

- Modules under the Apache License 2.0 (see [LICENSE-APACHE](../LICENSE-APACHE))
  start with SPDX lines naming their source.
- The OpenThai2.0-LATTE-WordSeg-Lite code, `iapp_ai/nlp/tokenizer/latte.py`:
  Apache License 2.0 (see [LICENSE-APACHE](../LICENSE-APACHE) and [NOTICE](../NOTICE)).
- Its model files in `iapp_ai/nlp/data/latte/` (the network, the dictionary and
  the character table): [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
  (see [LICENSES/CC-BY-SA-4.0.txt](../LICENSES/CC-BY-SA-4.0.txt)). Commercial use
  allowed. If you modify these files and share them, share them under the same
  license; this does not reach code that only uses them. The dictionary's
  entries from ICU also carry the Unicode license (see
  [LICENSES/Unicode-DFS-2016.txt](../LICENSES/Unicode-DFS-2016.txt)). The model
  was trained only on data whose licenses allow commercial use; [NOTICE](../NOTICE)
  lists the sources and their attributions.
- NLP Core's model and runtime are not in iapp-ai: they come in the
  `openthai2.0-nlp-core-lite` package, which the `nlp` extra installs and which
  carries its own licenses and notice. Commercial use allowed.
- The word, stopword and province lists in `iapp_ai/nlp/data/`:
  [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
