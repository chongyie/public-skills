[繁體中文](README.md) | **English**

[← Back to Home](../../README.en.md)

# biz-card-scanner

Scan business-card photos, recognize the contact details, and, after you confirm each card, write them into the user's Google Contacts. The original images are backed up to Google Drive.

The skill is not tied to any personal account. Search and write always use the Google Contacts of whoever is using it.

## What it does

- **Front and back pairing.** When several photos are uploaded together, it groups the front and back of the same card by layout, logo, name, and company, then handles one group at a time.
- **QR / vCard first.** If the card has an electronic-card QR code (vCard, MECARD, or a link to an electronic card), that data is used directly and OCR is skipped.
- **E.164 phone numbers.** Phone and fax numbers get a country code, and the domestic leading 0 is removed. Taiwan defaults to `+886`.
- **Bilingual zh/en mapping.** Chinese name, company, and address go in the formal fields. English goes in the phonetic fields, with a second organization and address kept alongside.
- **Duplicate check.** Before writing, it searches the user's Google Contacts. If a similar contact exists, you choose overwrite, merge, or a new person.
- **Google Drive backup.** Only after you confirm the write are the original images uploaded to the `名片存檔` folder on Google Drive, and the links stored on the contact.

## Prerequisites

- `contacts_tool` connected, so Google Contacts can be searched, created, and updated.
- Google Drive (`drive`) connected, so the `名片存檔` folder can be created and the card images uploaded.

## How to use

Give the assistant [`SKILL.en.md`](SKILL.en.md) in this directory. Upload card photos, or ask to scan a card, recognize a card, or add cards to contacts, and the assistant follows that skill.

The Traditional Chinese procedure is [`SKILL.md`](SKILL.md). The Traditional Chinese overview is [README.md](README.md).

## Changelog

### v1.0 (2026-12-18)

- Initial release. Front/back pairing, electronic-card QR codes first, E.164 phone numbers, bilingual Chinese/English field mapping, a duplicate choice of overwrite / merge / new person, and a Google Drive backup of the card images. Contacts are written to the user's Google Contacts. No account is hard-coded.
