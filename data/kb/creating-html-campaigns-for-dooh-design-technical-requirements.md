---
title: Creating HTML Campaigns for DOOH — Design & Technical Requirements
subtitle: 'Summary: This article explains the creative and technical requirements for designing HTML campaigns for Digital Out-of-Home (DOOH) screens, including duration, readability, and pixel resolution considerations.'
url: https://customers.doohclick.com/knowledge-base/creating-html-campaigns-for-dooh-design-technical-requirements
category: How-to guides
subcategory: HTML Guide
keywords:
- HTML
last_modified: '2025-11-25'
language: en
images: 0
tables: 0
words: 214
---

# Creating HTML Campaigns for DOOH — Design & Technical Requirements

Summary: This article explains the creative and technical requirements for designing HTML campaigns for Digital Out-of-Home (DOOH) screens, including duration, readability, and pixel resolution considerations.

### 1. Understanding DOOH HTML Campaigns

HTML ads on DOOH screens differ from online web banners. Key differences include:

- Ads play **repeatedly** throughout the hour
- Viewers stand **meters away**, not centimeters
- Text and elements must be large and readable
- Screens require **fixed durations**, not dynamic online loading

Always confirm:

- Required duration
- Viewing distance
- Responsive readability across the screens in the campaign

### 2. Pixel Resolution Requirements

DOOH screens require **exact pixel resolution matches**.

- LED screens must match the **exact screen resolution**
- HTML content is **not scaled** by DoohClick
- Incorrect resolution may result in display issues

#### If one HTML must support multiple screen sizes

Create:

- A **responsive HTML layout**
- Dynamic CSS that adapts to the player window

This ensures the campaign displays correctly across varied resolutions.

### 3. Best Practices for File Size & Quality

Most DOOH screens use **mobile data**, so assets must be small.

- Keep HTML, images, and videos as light as possible
- Avoid full motion video unless necessary
- Ensure total downloaded assets remain within a few MB

The DoohClick player preloads HTML **5–10 seconds before playback**, so:

- All assets must download quickly
- Heavy files may cause playback failure

#### Conclusion

Design HTML DOOH campaigns with correct resolution, readability, duration, and optimized file sizes to ensure smooth screen playback. Always verify compatibility with each screen’s requirements.
