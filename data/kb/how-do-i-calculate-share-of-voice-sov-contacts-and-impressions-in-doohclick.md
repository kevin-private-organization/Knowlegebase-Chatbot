---
title: How Do I Calculate Share of Voice (SoV), Contacts, and Impressions in DoohClick?
subtitle: 'Summary: This article explains how to calculate Share of Voice (SoV) from playouts, and how to convert campaign impressions into daily impressions using DoohClick’s standard inventory math. Includes full and short examples, plus guidance for multi-screen campaigns.'
url: https://customers.doohclick.com/knowledge-base/how-do-i-calculate-share-of-voice-sov-contacts-and-impressions-in-doohclick
category: FAQs
keywords:
- Configuration
- Contacts
- Customize
- Data
- Discounts
- FAQ
- Finance
- Offer
- Order
- Pricing
- Proposal
- Processes
- Share of Voice
- SoV
last_modified: '2025-11-24'
language: en
images: 0
tables: 0
words: 333
---

# How Do I Calculate Share of Voice (SoV), Contacts, and Impressions in DoohClick?

Summary: This article explains how to calculate Share of Voice (SoV) from playouts, and how to convert campaign impressions into daily impressions using DoohClick’s standard inventory math. Includes full and short examples, plus guidance for multi-screen campaigns.

#### How to Calculate Share of Voice (SoV)

SoV describes how much of the total available screen time your campaign occupies.

### Formula

**SoV = (Total sold seconds per day) ÷ (Total available seconds per day)**

### Example

Sales team sells **141 playouts per day**, each **15 seconds**:

1. **Calculate sold time**
   141 × 15s = **2,115 seconds/day**
2. **Calculate opening time**
   Example arena opening hours: 05:00–22:00 → 17 hours
   17 × 3600 = **61,200 seconds/day**
3. **Calculate SoV**
   2,115 ÷ 61,200 = **0.0345 → 3.45% SoV**

#### How to Calculate Contacts/Impressions

Use this when you know impressions delivered at a certain SoV and want to scale them to 100% SoV or calculate impressions per day.

### Example

A campaign runs 4 weeks (28 days):

- Sold SoV = **5%**
- Delivered impressions = **5,000**

### Steps

1. **Find the SoV multiplier**
   100 ÷ 5 = **20**
2. **Calculate impressions at 100% SoV (full capacity)**
   5,000 × 20 = **100,000 impressions / 28 days**
3. **Find impressions per day @100% SoV**
   100,000 ÷ 28 = **3,571 impressions/day**
4. **Apply your actual SoV**
   Example: For 3.45% SoV
   3,571 × 0.0345 ≈ **123 impressions/day**

#### Quick Method (Short Version)

1. **SoV multiplier** = 100 ÷ sold SoV
   Example: 100 ÷ 5 = 20
2. **Total impressions @100% SoV** = campaign impressions × multiplier
   5,000 × 20 = 100,000
3. **Daily impressions @100% SoV** = total impressions ÷ campaign days
   100,000 ÷ 28 = 3,571/day
4. **Per-screen logic**
   - Single screen: 3,571/day
   - Multiple screens: divide by number of screens

#### Multi-Screen Campaigns

If a campaign runs across several screens:

### Rule:

**Total daily impressions at 100% SoV must be divided across all screens.**

Example:

3,571 impressions/day @100% SoV

4 screens in the campaign → **893/day per screen**

At 3.45% SoV:

893 × 0.0345 ≈ **31 impressions/day per screen**

#### Easiest Way to Confirm Your Calculations

Create a **1-day proposal** on the screen with your desired SoV.

The DoohClick UI will show:

- Daily impressions
- SoV percentage
- Calculation breakdown

This is the most reliable method for validating impression maths.
