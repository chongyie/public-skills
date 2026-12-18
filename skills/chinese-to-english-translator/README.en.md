[繁體中文](README.md) | **English**

[← Back to Home](../../README.en.md)

# chinese-to-english-translator

A Chinese-to-English translation and vocabulary deep-dive tool. It turns a Chinese word, phrase, sentence, or paragraph into natural, idiomatic English, and switches mode automatically by how long the input is.

## What it does

- **Switches by length.** A word, a short term, or a phrase uses Mode A, a vocabulary deep dive. A full sentence or a paragraph uses Mode B, structural translation.
- **Mode A: word and phrase deep dive.** One to three natural English equivalents with part of speech, KK phonetics, an English definition and a Traditional Chinese explanation, etymology, three to five collocations, and two to three bilingual examples from business and everyday life.
- **Mode B: multi-style sentence and paragraph translation.** A default translation first, then Business / Formal, Conversational / Casual, and Concise / Punchy versions, plus the key words, collocations, and core sentence structure. Word-for-word Chinglish is avoided.
- **Industry terms first.** For business contracts, technology / AI, or electrical engineering, the industry-standard English term comes before the everyday usage.
- **Traditional Chinese explanations.** Analysis uses vocabulary customary in Taiwan, and pronunciation uses the KK phonetic format familiar to users in Taiwan. When the Chinese is ambiguous, the business / professional reading and the everyday reading are listed together, without stopping the reply.

## How to use

There is nothing to install. Give the assistant [`SKILL.en.md`](SKILL.en.md) in this directory. Enter a Chinese word, phrase, sentence, or paragraph, or ask how to say something in English, and the assistant follows that skill.

The Traditional Chinese procedure is [`SKILL.md`](SKILL.md). The Traditional Chinese overview is [README.md](README.md).

## Changelog

### v1.0 (2026-12-18)

- Initial release. Switches automatically by input length between Mode A (a deep dive on a word or phrase) and Mode B (multi-style translation of a sentence or paragraph). Includes sense disambiguation, industry-standard terminology, KK phonetics, word roots, collocations, example sentences, and three registers: Business / Formal, Conversational / Casual, and Concise / Punchy. Explanations stay in Traditional Chinese.
