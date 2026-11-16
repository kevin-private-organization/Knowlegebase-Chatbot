---
title: Can I upload Media Files with Non-Standard Durations?
subtitle: 'Summary: This article explains how DoohClick handles media files whose durations slightly exceed the defined spot length. It clarifies whether minor timing deviations are accepted and provides guidance on best practices when uploading such files.'
url: https://customers.doohclick.com/knowledge-base/can-i-upload-media-files-with-non-standard-durations
category: FAQs
keywords:
- Content
- Upload
- Playlist
last_modified: '2025-12-15'
language: en
images: 0
tables: 0
words: 250
---

# Can I upload Media Files with Non-Standard Durations?

Summary: This article explains how DoohClick handles media files whose durations slightly exceed the defined spot length. It clarifies whether minor timing deviations are accepted and provides guidance on best practices when uploading such files.

#### Media File Duration Flexibility

When uploading media files to DoohClick, the system allows for **minor variations in file duration**. Media files do **not need to be perfectly exact down to the millisecond** to be accepted.

In practice, files that are **slightly longer than the defined spot length** (for example a few hundredths of a second) can be uploaded and scheduled without issue, as long as they remain within reasonable tolerance of the intended duration.

This flexibility exists to account for:

- Encoding variations
- Frame-rate rounding
- Export differences between video tools

#### Example: Slightly Over-Length Media File

**Scenario:**

A campaign is booked using a **5-second spot length**.

- Intended file duration: **5.00 seconds**
- Actual uploaded file duration: **5.02 seconds**

**Result:**

The file can be uploaded, related to the order, and scheduled as expected. The small difference in duration does not prevent playback or campaign delivery.

#### Best Practices

- Always verify the **rule set duration range** applied to the screen
- Upload the file and **relate it to a test or live order** to confirm behavior
- If a file is rejected, re-export it to be closer to the target duration
- Avoid larger deviations that exceed rule-set limits

If unexpected behavior occurs during upload or playback, contact support for assistance.

#### Conclusion

DoohClick allows minor deviations in media file duration, and files that are slightly longer than the defined spot length can still run correctly. As a best practice, always test the file in an order to confirm proper scheduling and playback.
