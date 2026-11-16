---
title: HTML Caching, Chromium Compatibility & Testing Requirements
subtitle: 'Summary: This article covers caching rules, supported Chromium versions in the DoohClick Player, and how to test HTML campaigns before launch.'
url: https://customers.doohclick.com/knowledge-base/html-caching-chromium-compatibility-testing-requirements
category: How-to guides
subcategory: HTML Guide
keywords:
- HTML
last_modified: '2025-11-25'
language: en
images: 0
tables: 0
words: 179
---

# HTML Caching, Chromium Compatibility & Testing Requirements

Summary: This article covers caching rules, supported Chromium versions in the DoohClick Player, and how to test HTML campaigns before launch.

### 1. Cache Control Requirements

DOOH HTML reloads **multiple times per hour**.

To avoid unnecessary data usage:

- Use proper browser cache headers
- Cache all static assets
- Avoid forcing “no-cache” unnecessarily

Caching is essential for screens running on mobile data.

### 2. Chromium Versions Used in DoohClick

HTML is rendered by the DoohClick Player’s embedded Chromium engine.

#### Windows 10 or newer

- Uses **Chromium Embedded Framework (CEF) 128.0.6613.144**

#### Older Windows (e.g., Windows 7)

- Falls back to **Chromium 72.0.3626.28**

Why this matters:

- Newer Chromium supports modern HTML5 features
- Older Chromium may require compatibility adjustments
- Always test for both versions if unsure

### 3. How to Test HTML Campaigns Before Going Live

#### Step 1 — Test Locally

- Use a **Chromium Embedded Framework (CEF)** client
- Test animations, fonts, transitions, preload times, and responsiveness

#### Step 2 — Upload to a Demo Screen

- Upload HTML ZIP to a test screen
- Confirm playback timing
- Ensure assets preload correctly
- Validate final visual quality

#### Conclusion

Proper caching, Chromium compatibility, and thorough testing ensure stable, predictable playback on all DOOH screens. Always test locally before publishing.
