---
title: Understanding Material Specifications and Aspect Ratio Matching in DoohClick
subtitle: 'Summary: This article explains how DoohClick groups screens using minimum and maximum pixel values to reduce the number of productions needed. By approving a pixel range with a shared aspect ratio, screen owners can use one creative file across multiple screens.'
url: https://customers.doohclick.com/knowledge-base/understanding-material-specifications-and-aspect-ratio-matching-in-doohclick
category: Understanding
subcategory: Inventory
keywords:
- Inventory
- Player
- Resolution
- Rule Set
- Screens
last_modified: '2025-11-20'
language: en
images: 1
tables: 1
words: 402
---

# Understanding Material Specifications and Aspect Ratio Matching in DoohClick

Summary: This article explains how DoohClick groups screens using minimum and maximum pixel values to reduce the number of productions needed. By approving a pixel range with a shared aspect ratio, screen owners can use one creative file across multiple screens.

### Why Max/Min Material Specifications Are Used

Screen owners can define **minimum** and **maximum** pixel values for each screen in DoohClick.

If multiple screens share the **same aspect ratio**, DoohClick will automatically calculate a **common denominator resolution** that fits within all screens’ approved size ranges.

This allows:

- One production to be used across many screens
- Fewer creative re-sizes
- Faster campaign delivery
- Reduced cost for advertisers and production teams

### How the System Determines a Common Denominator

DoohClick looks for screens that share:

1. The **same aspect ratio**, and
2. A pixel size that falls **within the allowed min/max range** for each screen

Those screens are then grouped together in one “package” under a **common denominator resolution**.

### Example: Screen 4 Material Specifications

Let’s use **Screen 4** as an example.

#### Physical resolution:

- **500 × 320 pixels** (minimum size)

#### Approved scaling:

- May be scaled UP to **4×**
- **Maximum size:** **2000 × 1280 pixels**

This creates a valid pixel range of:

- **Min:** 500×320
- **Max:** 2000×1280

Because Screen 4’s aspect ratio is consistent (25:16 ≈ 1.56), the system can match it with other screens sharing the same ratio, even if they have different pixel sizes.

[Screenshot]

### Example Aspect Ratio Matches for Screen 4

**Screen 4 Aspect Ratio:**

**25:16  →  1.56**

Below are valid resolutions in the same ratio that may appear when grouped:

| **Screen** | **Resolution** | **Notes** |
| --- | --- | --- |
| Screen 3 | **2000 × 1280** | Upper range of Screen 4’s allowed max |
| Screen 2 | **1500 × 960** | Another approved max range screen |
| Screen 4 | **500 × 320** | Minimum / physical size |
| Screen 1 | **250 × 160** | A downscaled version with identical aspect ratio |

DoohClick can choose **any of these resolutions** as the common denominator when grouping screens for a package, depending on which values fit all screens’ min/max limits.

### When Screens Are Grouped Together

Screens with:

- The **same aspect ratio**, and
- A **min/max resolution range that overlaps**

…will be grouped under one unified material requirement.

This means:

- You upload **one creative file** in the shared ratio
- The system ensures it displays correctly on all grouped screens
- No additional resizing is needed unless a screen falls outside the range

### Conclusion

By using minimum and maximum pixel values along with aspect ratio matching, DoohClick significantly reduces the number of productions required for multi-screen campaigns.

Screens like **Screen 4**, with flexible sizing, can be used interchangeably with other screens using the same ratio — making scheduling faster, easier, and more efficient.
