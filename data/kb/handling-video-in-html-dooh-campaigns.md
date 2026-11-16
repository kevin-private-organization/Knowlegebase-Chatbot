---
title: Handling Video in HTML DOOH Campaigns
subtitle: 'Summary: This article explains how to synchronize full-motion video playback in HTML DOOH campaigns and provides the recommended JavaScript code for controlling playback.'
url: https://customers.doohclick.com/knowledge-base/handling-video-in-html-dooh-campaigns
category: How-to guides
subcategory: HTML Guide
keywords:
- HTML
last_modified: '2025-11-25'
language: en
images: 0
tables: 0
words: 166
---

# Handling Video in HTML DOOH Campaigns

Summary: This article explains how to synchronize full-motion video playback in HTML DOOH campaigns and provides the recommended JavaScript code for controlling playback.

### 1. Understanding Video Loading in DoohClick

The DoohClick player **preloads your HTML 5–10 seconds** before it appears on screen.

Without correct scripting:

- Videos may autoplay too early
- Videos may be out of sync with scheduled screen time

### 2. Use the DoohClick Player Extension for Synchronized Playback

Add this script to ensure video **starts at the correct moment**:

```
<script>

    // check if DoohClick player extension is available

    if (window.mediacast != null) {

        // start video when HTML page starts to display

        window.mediacast.OnStarted = function() {

            var video = document.getElementById("video");

            if (video != null) {

                video.play();

            }

        };

    }

</script>
```

##### What This Script Does

- Prevents premature video playback
- Ensures video starts **exactly** when the ad appears
- Improves synchronization for motion-heavy ads

### 3. Final Testing

After adding the script:

1. Test locally with a CEF viewer
2. Upload to a demo screen
3. Confirm correct video start timing

#### Conclusion

Using the DoohClick extension ensures synchronized playback for video-based HTML ads. Always test to verify correct timing and performance before launching your campaign.
