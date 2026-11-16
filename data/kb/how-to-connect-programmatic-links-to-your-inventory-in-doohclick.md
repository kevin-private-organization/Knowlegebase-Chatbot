---
title: How to Connect Programmatic Links to Your Inventory in DoohClick
subtitle: Summary This article explains how to connect programmatic supply-side platform (SSP) links to your digital inventory in DoohClick. It covers setting up SSP links, creating programmatic proposals, relating content, scheduling, and configuring Vistar-specific settings.
url: https://customers.doohclick.com/knowledge-base/how-to-connect-programmatic-links-to-your-inventory-in-doohclick
category: How-to guides
subcategory: Digital Inventory
keywords:
- Programmatic
- Player
- scheduling
- Configuration
last_modified: '2026-02-19'
language: en
images: 0
tables: 0
words: 362
---

# How to Connect Programmatic Links to Your Inventory in DoohClick

Summary This article explains how to connect programmatic supply-side platform (SSP) links to your digital inventory in DoohClick. It covers setting up SSP links, creating programmatic proposals, relating content, scheduling, and configuring Vistar-specific settings.

#### How to Connect Programmatic Links to Inventory

### 1. Add the Programmatic Link in Manage SSP

1. Navigate to Screenlist and select actions on the screen you want to add the link to. Pick the option Manage SSP.
2. Select the **SSP provider** you want to use (e.g., Vistar, HiveStack, Place Exchange).
3. Paste or enter the **programmatic link** provided by your SSP.
4. Save your settings.

This connects the SSP feed to your DoohClick inventory structure.

### 2. Create a Programmatic Proposal

When creating your proposal:

1. Go to **Proposals → Create New Proposal**.
2. Fill in your client, booking details, and screens as usual.
3. In the **final step**, set:
   - **Campaign Type:** *Programmatic*
   - **VAST Type:** Select the SSP that you connected earlier

This ensures that the correct SSP connection is used for delivery and reporting.

### 3. Relate and Approve Programmatic Content

After creating the proposal:

1. Navigate to **Relate and Approve Content per Screen**.
2. Approve the material for each screen.
3. Click **Relate to Screen**.
4. Confirm that the **SSP link is correctly visible** at the screen level.

This step validates that the content is linked to the correct SSP endpoint.

### 4. Save vs. Save & Schedule

- **Save & Schedule:**
  Select this if the campaign should go live **today**. This immediately pushes the programmatic activation.
- **Save:**
  If the start date is in the **future**, press Save. DoohClick will automatically schedule the programmatic campaign at midnight local time on the selected start date.

### 5. Vistar-Specific Setup (Required Before Connecting SSP)

If you are connecting Vistar:

1. Go to **Screens → Vistar Settings**.
2. Enter the **Network** and **Key** provided by Vistar.
3. Navigate to **Manage SSP**.
4. Select **Vistar** as your SSP.
   - DoohClick will automatically populate the Network and Key fields based on your Vistar settings.
5. Add the **VenueID** from your Vistar configuration.

This completes the Vistar integration and ensures all screens are addressable for programmatic delivery.

#### Conclusion

Connecting programmatic SSP links in DoohClick requires setting up the SSP, assigning programmatic configurations during proposal creation, approving content, and scheduling correctly. For Vistar users, network credentials must be configured before linking. Following these steps ensures your inventory is successfully activated for programmatic DOOH delivery.
