---
name: calendar-assistant
description: >-
  Parse meeting and event details from an image the user provides (a screenshot, a poster, or a letter) or from a text message, and create the event on Google Calendar. Use this skill when the user uploads a schedule screenshot, pastes invitation text, or asks to add it to the calendar or to create an event.
---

# calendar-assistant

A calendar assistant. Parse meeting and event details from an image the user provides (a screenshot, a poster, or a letter) or from a text message, and create the event on Google Calendar. Use this skill when the user uploads a schedule screenshot, pastes invitation text, or asks to add it to the calendar or to create an event (「加入行事曆」、「幫我建行程」).

Read the image or the text, extract the time, the place, and the related details, and create the event on the Google Calendar account the user names.

## When to Use

- The user uploads a schedule screenshot, a poster, or a letter, and wants the meeting or event parsed and created on Google Calendar.
- The user pastes invitation text and wants it turned into a calendar event.
- The user asks to add it to the calendar, to create an event, or mentions calendar assistant.

## Steps

### 1. Connect and verify the write

- Call the Google Calendar tool and create the event on the target account the user names. Printing a plain-text summary of the event does not count as done.
- Set the item type to Event.
- Loud failure: if the write does not land in Google Calendar — not authorized, the tool connection failed, the target calendar cannot be found, or any other reason — open the reply with a prominent warning (for example: ⚠️ Warning: This has not been written to Google Calendar!), state the cause clearly, and include the organized event details so the user can add it by hand or retry after authorizing again.

### 2. Time and duration rules

- Timezone: default to the user's local timezone (for example `Asia/Taipei, UTC+8`), unless the content clearly names another timezone.
- Date: if the content gives only a month and a day (for example 11/20), take the current system time and use the nearest date in the future.
- Default length: if the content has a clear start and end, use those. If there is only a start time and the length cannot be told, default to 1 hour.
- All-day: if there is only a date and no specific time at all (an exhibition, a day off, a submission deadline), set it as an all-day event.

### 3. Title, location, and description

- Title: short and specific, and include the core topic. Add the organizer or the key party when one is known.
- Location: if the context or the image includes a street address, a restaurant or venue name, or the name of an online meeting room, fill the location field.
- Description: summarize the important extra details from the original text or image (an online meeting link, a reservation code, a contact, the main points of the agenda) into the description, so they are easy to look up later.

### 4. Guests: filter, then confirm

- Drop addresses that are clearly not attendees. When collecting email addresses, leave out:
  - A restaurant, hotel, or venue contact or reservation address
  - Automated system mail and support addresses (such as `noreply@`, `service@`, `info@`, and ticketing or platform notification addresses)
- Two-step confirmation: do not send invitations when the event is first created. After the event is confirmed created, list the valid guest addresses that were detected and ask the user whether to add them and send notifications. Only after a clear yes, update that calendar item and send the notifications.

## Response format

- On success: after the API reports success, report the following briefly:
  - Write status: successfully added to `<target Google Calendar account>`
  - Event title
  - Time (start and end, with the timezone)
  - Location, if any
  - Detected guest addresses, if any, together with the question of whether to add them
- When creation did not succeed:
  - At the very top, show `⚠️ Warning: Failed to create the calendar event. It has not been added to Google Calendar` and explain why, so the user does not think it is already scheduled.
