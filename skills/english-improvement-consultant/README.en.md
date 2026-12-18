[繁體中文](README.md) | **English**

[← Back to Home](../../README.en.md)

# english-improvement-consultant

An English improvement consultant. It corrects grammar, spelling, and punctuation, and offers idiomatic rewrites for the situation. It runs only when the user explicitly asks for an edit or a polish.

## What it does

- **Error analysis and correction.** Marks grammar, word-choice, spelling, or punctuation errors and explains them in plain language, with the linguistic and cultural background (preposition collocations, tense consistency, subject-verb agreement). One corrected version brings every fix together and stays close to the original meaning. When no context is given, the baseline is professional business interaction (Professional Business).
- **Three rewrite styles.** Every reply includes Casual / Conversational, Professional Business, and Concise / Direct. A word limit, required keywords, an academic formal version, or a target reader takes priority when the user specifies one.
- **Idiomatic vocabulary and nuances.** For the key expressions, two or three synonyms or phrases that native speakers use often, with a short note on the nuance and when each one fits.
- **Trigger boundary.** It runs only when the user explicitly asks for a grammar check, a correction, clearer wording, a rewrite for another situation, or a more idiomatic phrasing. An English word or paragraph pasted with no request to edit goes to [`english-to-chinese-and-english-dictionary`](../english-to-chinese-and-english-dictionary/README.en.md).

## How to use

There is nothing to install. Give the assistant [`SKILL.en.md`](SKILL.en.md) in this directory. Paste an English sentence or paragraph and explicitly ask to correct the grammar, improve the wording, polish or rewrite it, ask how to write it better, or ask for a business, casual, or concise version, and the assistant follows that skill.

The Traditional Chinese procedure is [`SKILL.md`](SKILL.md). The Traditional Chinese overview is [README.md](README.md).

## Changelog

### v1.0 (2026-12-18)

- Initial release. Error analysis with a fully corrected version, three rewrite styles (Casual, Professional Business, and Concise), and the nuances of two or three idiomatic alternatives. When no context is given, the baseline is professional business interaction. An English word or paragraph pasted with no edit request goes to english-to-chinese-and-english-dictionary.
