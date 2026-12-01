# iapp-ai — iApp AI Marketplace Python SDK

Synchronous Python SDK for the [iApp AI Marketplace](https://iapp.co.th) APIs
(Thai OCR, eKYC, face, NLP, speech, and more). Each method is a thin wrapper that
returns the raw [requests.Response](https://requests.readthedocs.io/), so you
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
| Every task in one call | `analyze`, `analyze_batch` |
| Sentences | `sent_tokenize`, `sent_spans` |
| Clauses | `clause_tokenize`, `clause_spans` |
| Words | `word_tokenize`, `tokenize`, `tokenize_batch`, `tokenize_nbest` |
| POS tags | `pos_tag` |
| Named entities | `ner`, `ner_batch` |
| Dependency trees | `dependency_parse` |
| Constituency trees | `constituency_parse`, `word_trees` |
| CoNLL-U output | `to_conllu` |

The class `NLPCore` has the same functions as methods, with a batch method for
each task.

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
