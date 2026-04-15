# Inquiry Email Automation

This project automates inquiry email triage using Google Cloud Platform, Google Apps Script, Gemini, and Google Sheets.

New Gmail messages are scanned by Apps Script, sent to a GCP HTTP function for AI analysis, and then classified as inquiry or non-inquiry. Valid inquiries are extracted into structured fields and written to Google Sheets for tracking.

## Workflow

1. Apps Script scans recent Gmail messages.
2. New email content is sent to a GCP backend.
3. Gemini checks whether the email is a business inquiry.
4. Inquiry details are extracted and written to Google Sheets.
5. Processed emails are labeled to avoid duplicate handling.

## Tech Stack

- Python
- Google Cloud Functions
- Google Apps Script
- Google Gemini API
- Google Sheets API
- gspread


## Result

- Reduced manual email screening
- Automatically ignored non-inquiry emails
- Logged structured inquiry data into Google Sheets
- Added label-based deduplication for repeat-safe processing

## Final Note

I also prepared a separate document summarizing my testing for this project.

After completing the project, I considered an additional security scenario: an attacker might attempt to use prompt injection to contaminate the data written into Google Sheets. In theory, the backend can only append new rows and does not modify existing records, so any impact should be limited to newly added data rather than other users' stored information. The original emails always remain in the mailbox and are only labeled as processed_by_AI. Staff can review those processed emails at any time to verify the results and make sure that no customer inquiry has been missed.

If you notice any other possible security issues, feel free to connect with me on LinkedIn using the link below. I would be very happy to discuss them. If this document contains any infringing or unintentionally exposed information, I sincerely apologize and would greatly appreciate being notified as soon as possible so I can revise or remove it immediately.

Overall, this was a very interesting attempt, and I had a lot of fun building it. It helped me see how far AI can go in improving everyday work. In this project, for example, the classification of email types depends heavily on Gemini's reasoning ability. Going forward, I would like to keep exploring how AI can be embedded into more workflows to improve our day-to-day work.

If your company has other automation needs, feel free to connect with me on LinkedIn as well. I would be glad to discuss ideas and help if I can.

LinkedIn: https://www.linkedin.com/in/zelinliu-alexliu/

