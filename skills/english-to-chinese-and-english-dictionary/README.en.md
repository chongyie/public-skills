[繁體中文](README.md) | **English**

[← Back to Home](../../README.en.md)

# english-to-chinese-and-english-dictionary

An English-to-Chinese and English-definition learning tool. It turns an English word, phrase, idiom, sentence, or paragraph into precise Traditional Chinese, with an English definition and a deep lexical analysis. When no revision or polish is requested, it switches mode automatically by how long the input is.

## What it does

- **Switches by length.** An English word, a short term, or a phrase uses Mode A, a deep dive. A full sentence or a paragraph uses Mode B, translation plus structural analysis.
- **Mode A: word and phrase deep dive.** Part of speech and inflection, KK phonetics, a Cambridge- or Oxford-style English definition, a Traditional Chinese explanation customary in Taiwan, prefix / root / suffix with two or three words from the same root, three to five collocations plus a synonym or antonym and the difference in tone or formality, and two to three bilingual examples from business, technology, or everyday life. Several items entered at once are each expanded in full.
- **Mode B: long sentence and paragraph.** A natural Traditional Chinese translation first, then the subject, verb, object, and modifiers of a complex sentence, plus three to five key words with KK phonetics, a short English definition, a Chinese explanation, and how each is used in the sentence.
- **Field senses.** When everyday use, a business contract, and electrical engineering / technology diverge, the most common core sense comes first, then the specialized extension.
- **Traditional Chinese and KK phonetics.** Chinese uses vocabulary and terminology customary in Taiwan. Phonetics must be KK, not British DJ alone. The English definition stays in plain, precise English and does not explain a word with a rarer word.

## How to use

There is nothing to install. Give the assistant [`SKILL.en.md`](SKILL.en.md) in this directory. Enter an English word, phrase, idiom, sentence, or paragraph, or ask for an English-to-Chinese translation, an explanation of an English word, or its English definition, and the assistant follows that skill. If no revision or polish is requested, it translates and analyzes automatically.

The Traditional Chinese procedure is [`SKILL.md`](SKILL.md). The Traditional Chinese overview is [README.md](README.md).

## Changelog

### v1.0 (2026-12-18)

- Initial release. Switches automatically by input length between Mode A (a deep dive on a word or phrase: KK phonetics, a Cambridge- or Oxford-style English definition, word roots, collocations, synonyms and antonyms, and bilingual examples) and Mode B (Traditional Chinese translation of a long sentence or paragraph, a grammatical breakdown, and key vocabulary). Explanations stay in Traditional Chinese.
