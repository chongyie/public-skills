---
name: biz-card-scanner
description: >-
  Scan and recognize one or more business-card photos. Pair the front and back automatically, prefer an electronic-card QR code when one is present, and back up the original card images to Google Drive. Map bilingual Chinese and English details, internationally formatted phone numbers, the Taiwan tax ID (統一編號), and card-image links into Google Contacts fields. After the user confirms or edits each card, write the contact into the user's Google Contacts. Use this skill when the user uploads business-card photos, asks to scan or recognize a card, asks to add cards to contacts, or mentions biz card scanner.
allowed-tools: contacts_tool drive
---

# biz-card-scanner

Take a batch of business-card photos the user uploaded, pair each card's front and back, and handle one card at a time. If a card has a QR code, decode it first and check whether it is an electronic card (vCard, MECARD, or a link to one). When it is, use that data and skip OCR. Otherwise run high-accuracy text recognition. After bilingual Chinese/English mapping, international phone formatting, and a duplicate check (overwrite, merge, or a different person), wait for the user to confirm. Then back up the card images to Google Drive and write the image links together with the contact into the user's Google Contacts.

## When to Use

- The user uploads one or more business-card photos and wants them recognized and imported into Google Contacts.
- The user explicitly asks for "Biz card scanner", "掃描名片", "名片建檔", or "把這些名片加到聯絡人" (or the English equivalents: scan these cards, file these cards, add these cards to contacts).
- The upload includes the front and back of the same card, or cards for several different people.

## Steps

### 1. Inventory the images and pair front with back

- Look at every card photo in this upload. Group images that belong to the same card by layout, logo, colors, and how the Chinese and English names, company, phone, email, and URL relate to each other.
- When there are two or more photos, first list the groups briefly. For example: Group 1: image 1 + image 2 (front and back). Group 2: image 3 (single side).
- If the grouping is unambiguous, start on group 1. If a pairing is uncertain, ask the user to confirm the groups before continuing.

### 2. Handle one card at a time

- Each reply covers only one card group, so details do not get mixed and a confirmation is not skipped.
- Always show progress in the heading, for example 【Card 1 / 3】.
- Start the next group only after the user has confirmed this card and it has been written successfully, or after the user explicitly says to skip it.

### 3. Check for a QR code first, and parse an electronic card

- Check the current group, both front and back, for a QR code.
- If there is a QR code, decode it immediately and decide whether it is an electronic card:
  - An embedded electronic card (vCard / `BEGIN:VCARD`, or MECARD): parse its fields and use them as the primary source. Do not OCR that card. Say at the heading or the opening line: "Data taken directly from the electronic-card QR code."
  - A URL to an electronic card (a `.vcf` download, or a profile page on an electronic-card service): try to read that URL. If it returns a complete contact, use it and skip OCR. If it cannot be read, requires a login, or the page does not contain the full contact, fall back to text recognition.
  - Not an electronic card (a company website, an official LINE account, a social link, or an event page): keep it as ordinary information (website in `websites`, LINE ID in `job_description`) and continue with the normal OCR flow.
- Whether the data came from an electronic-card QR code or from OCR, still apply step 4 (formatting), step 5 (duplicate check), and step 6 (confirmation).

### 4. Recognize the data and standardize the format

- Mark uncertainty honestly. On the OCR path, any character that is glare, blur, covered, or otherwise unsure is marked `[needs confirmation]`. Do not guess the missing character.
- International phone numbers (E.164):
  - Every phone and fax number gets a country code. Drop the domestic trunk prefix `0` in front of an area code or a mobile number.
  - Taiwan examples (default country code `+886`):
    - Mobile: `0912-345-678` → `+886 912 345 678`
    - Landline: `03-512-3456` → `+886 3 512 3456`
    - With an extension: `02-2345-6789 ext. 123` → `+886 2 2345 6789 #123`
    - Fax: `02-2345-6780` → `+886 2 2345 6780`
  - Other countries (Japan `+81`, the United States `+1`, and so on) follow that country's international format. Drop a domestic leading `0` the same way.
  - Type mapping: mobile is `mobile`, a company or main number is `work`, and fax is `workFax`.
- File Chinese and English together on the same contact:
  - When the card has both Chinese and English, keep both in full on one contact:
    - Names (`names`): put Chinese in the formal fields (`family_name` for the surname, `given_name` for the given name). Put the English given name and surname in the phonetic fields (`yomi_given_name`, `yomi_family_name`). If the English name is not split, or only a full English name is printed, use `yomi_full_name`. If the card is in only one language, put that name in the formal fields.
    - Organizations (`organizations`): create one Chinese organization and one English organization. Each has `name`, `department`, and `title`, with `type` set to `work`.
    - Addresses (`addresses`): create one Chinese address and one English address. Split each into `postal_code`, `country`, `country_code`, `region`, `locality`, `street_address`, and `extended_address`, with `type` set to `work`.
- Nonstandard fields and notes (Taiwan tax ID, LINE ID, card-image links):
  - The Google Contacts write API does not support native custom fields or native notes. Write this extra business information, and the card-image links, into `job_description` on the primary organization (prefer the Chinese organization) so it is kept in full and remains searchable.
  - Format (separate items with ` | `). These labels are written in Traditional Chinese, exactly as shown:
    - Single-sided card: `統一編號：12345678 | LINE ID：example_id | 名片影像：<Drive link>`
    - Front and back: `統一編號：12345678 | 名片影像（正面）：<Drive link 1> | 名片影像（反面）：<Drive link 2>`
  - Put a company site, a social profile, or a personal page in `websites`.
- Other fields:
  - Put email in `emails` (`type` defaults to `work`).
  - Put an extra alias that is not the formal English name in `nicknames`.
  - Keep the record to what is on the card. Do not ask for, or add, the date or the occasion when the people met.

### 5. Check for a duplicate before every write

- Before each write (do this while showing the confirmation table), call `contacts_tool:search_people`. Search the user's Google Contacts by name, English name, email, and mobile number, either one at a time or combined.
- If a similar or duplicate contact already exists, list that contact's key details above the confirmation table (name, company and title, phone, email) and ask the user which of these to do:
  - **Overwrite**: replace the matching fields on the existing contact with this card's new data (`contacts_tool:update_contacts`).
  - **Merge**: keep what is already stored, add the fields this card has that are new or different (a new phone, email, title or company, address, tax ID, LINE ID, or card-image link), and drop duplicates (`contacts_tool:update_contacts`).
  - **Different person**: treat them as different people and create a brand-new contact (`contacts_tool:create_contacts`).
- If nothing matches, say "No duplicate contact found. A new contact will be created." and go on to confirmation.

### 6. Confirm the field table, and apply edits

- Show every field about to be written, and its value, in a clear table. Separate Chinese from English, show each phone type, and show the tax ID, LINE ID, and similar notes inside the job description. Say that, after confirmation, the card images will be uploaded to the `名片存檔` folder on Google Drive and the links will be attached.
- Ask the user to confirm. A reply of "OK", "confirm", or "write it" writes the contact as shown. The user can instead say which fields to change, add, or remove. If a duplicate was found, do not write until the user explicitly chooses overwrite, merge, or different person.
- If the user requests a change, show the updated confirmation table again, or write immediately when the instruction is explicit. A plain text correction that the user says to write now can be written directly.

### 7. Back up the card images, write the contact, and continue

- Step 7a (upload the card images to Google Drive):
  - After the user confirms the write, search Google Drive for a folder named `名片存檔` (`drive:search_files`). If it does not exist, create it in the root (`drive:create_file`, `mime_type`: `application/vnd.google-apps.folder`).
  - Upload this group's original image files into `名片存檔`, using the local `file://` URI and the matching `mime_type` (for example `image/jpeg` or `image/png`):
    - Single-sided filename: `<name>_<company>.<ext>` (omit the company segment when there is no company)
    - Front and back filenames: `<name>_<company>_正面.<ext>` and `<name>_<company>_反面.<ext>` (`正面` is the front, `反面` is the back)
  - Take the links from the upload and write them into the primary organization's `job_description`:
    - Single-sided: `名片影像：<link>`
    - Front and back: `名片影像（正面）：<link 1> | 名片影像（反面）：<link 2>`
- Step 7b (write to Google Contacts):
  - Call `contacts_tool:create_contacts` for a new contact or a different person, or `contacts_tool:update_contacts` for overwrite or merge, and write into the user's Google Contacts.
  - After a successful write, report how this contact was handled (created, overwritten, or merged), a short summary (name and company), and the saved card-image links.
- Step 7c (continue to the next card):
  - If another group remains, start it immediately and show its confirmation table. When every group is done, briefly summarize how many contacts were written and whether any were skipped.

## Field Mapping Reference

| Card content | Google Contacts field | Notes |
| --- | --- | --- |
| Chinese name | `names[0].family_name` / `given_name` | Chinese goes in the formal name fields |
| English name | `names[0].yomi_family_name` / `yomi_given_name` / `yomi_full_name` | English goes in the phonetic (yomi) fields |
| Chinese company / department / title | `organizations[0]` (`name`, `department`, `title`, `type`: `"work"`) | Primary organization |
| English company / department / title | `organizations[1]` (`name`, `department`, `title`, `type`: `"work"`) | Kept alongside when an English version exists |
| Tax ID (統一編號), LINE ID, card-image links | `organizations[0].job_description` | Example: 統一編號：12345678 \| 名片影像（正面）：&lt;連結1&gt; \| 名片影像（反面）：&lt;連結2&gt; |
| Mobile / landline / fax | `phones[]` (`value`, `type`: `mobile` / `work` / `workFax`) | International format: add the country code and drop the leading 0 |
| Email | `emails[]` (`value`, `type`: `"work"`) | More than one is allowed |
| Chinese address | `addresses[0]` (`type`: `"work"`) | Split into the address subfields |
| English address | `addresses[1]` (`type`: `"work"`) | Kept alongside when an English version exists |
| Website / social link | `websites[]` (`value`) | Company site or a personal link |

## Gotchas

- An electronic-card QR code comes first, and it still has to be standardized. Phone numbers taken straight from vCard or MECARD must be checked for international format (drop the leading 0), and they still go through the duplicate check and user confirmation.
- Upload images only after confirmation. Wait until the user confirms that this card should be written, then upload the photos to the `名片存檔` folder on Google Drive. A skipped card should not leave an extra file behind.
- Never keep the domestic leading 0. For Taiwan, `+886 0912...` and `+886 02...` are both wrong. Drop the 0 and write `+886 912 ...` and `+886 2 ...`.
- A duplicate must be asked about before any write. If search finds an existing contact, do not decide on your own to update it or to create a new one. List the old data first and let the user choose overwrite, merge, or different person.
- Merge and overwrite need the full identifiers. When calling `contacts_tool:update_contacts`, pass the `contact_id` and `fingerprint` that were read back. On merge, send every existing field that should be kept. Fields you do not send back can be cleared.
- One group at a time. Even if the user uploads five photos at once, finish recognition, confirmation, and the write for group 1 before starting group 2.
- Do not guess. If a number on the card (tax ID, phone, extension) or an English spelling is at all unclear, mark it `[needs confirmation]` and ask the user to check it.
