---
title: 4. Detailed Explanation of the DoohClick Data Load Sheet
subtitle: Each section is described in detail, providing clear understanding of what can be input and what is required data (marked with *).
url: https://customers.doohclick.com/knowledge-base/detailed-explanation-of-the-doohclick-data-load-sheet
category: Onboarding & Getting Started
subcategory: OnBoarding
keywords:
- OnBoarding
- Data
- Configuration
last_modified: '2025-11-18'
language: en
images: 0
tables: 2
words: 633
---

# 4. Detailed Explanation of the DoohClick Data Load Sheet

Each section is described in detail, providing clear understanding of what can be input and what is required data (marked with *).

### 1. Introduction

**Purpose:**

This is an informational tab outlining the onboarding process and how the data load fits into it.

**What to do:**

No action required — it’s for reference only.

### 2. Clients

**Purpose:**

Defines your **media owner(s)**, **advertisers**, or **agencies** who will be active in the platform.

**Columns Explained:**

| **Column** | **Description** | **Why it’s Required** |
| --- | --- | --- |
| **Name *** | Legal or trading name of the company. | Used to create your client or tenant record in DoohClick. |
| **Tax No (VAT-no)** | Registered tax number. | Needed for invoicing compliance. |
| **Email *** | Company email for main contact. | Used for automated communications and login creation (if user-linked). |
| **Business Phone** | Primary contact phone number. | Optional, helps identify contacts quickly. |
| **Address Name** | Name of billing or office address. | Ensures correct invoice destination. |
| **Invoice Address Country / City / Postal Code** | Full billing address details. | Enables accurate invoice formatting and tax jurisdiction. |
| **Invoice Address *** | Street address for invoices. | Required for customer records. |
| **Invoice Address Email *** | Billing or finance contact email. | Required for invoice delivery and audit trail. |

**Why this matters:**

These records form the base of your **client hierarchy** in the system — connecting campaigns, billing, and reporting to the correct entities.

### 3. Agreements

**Purpose:**

Defines contractual relationships between different parties (e.g., landlord ↔ tenant or operator ↔ partner) and how revenue and time are shared.

**Columns Explained:**

| **Column** | **Description** | **Why it’s Required** |
| --- | --- | --- |
| **Name *** | Name of the agreement (e.g. “DOOH Media Corp – Landlord UK”). | Uniquely identifies each agreement in your platform. |
| **Shareholder *** | Main tenant or network operator. | Establishes ownership of ad time and revenue. |
| **Other Part Shareholder *** | Secondary party in the agreement. | Defines shared control or partnership. |
| **Time Share *** | Percentage of total ad time allocated to tenant. | Determines scheduling rights. |
| **Other Party Time Share *** | Ad time allocated to the partner. | Ensures total equals 100 %. |
| **Revenue Share *** | Percentage of revenue retained by tenant. | Used for revenue distribution calculations. |
| **Other Party Revenue Share *** | Revenue share for the partner. | Completes the financial split. |
| **Screens *** | List of screens included in this agreement. | Links contracts directly to assets for automation. |

**Why this matters:**

These parameters power **revenue attribution** and **content scheduling rules**, ensuring both sides of an agreement are correctly represented in the platform.

### 4. Screens – Digital

**Purpose:**

Lists all digital screens in your network — the backbone of your operational setup.

**Typical data points:**

- Screen ID or Name *
- Location or Venue *
- Format / Resolution / Orientation
- City / Country / GPS coordinates (if applicable)
- Associated Agreement or Owner

**Why it’s important:**

Digital screen data enables campaign scheduling, monitoring, and proof-of-play reporting. Each entry corresponds to a physical player device or virtual screen inside DoohClick.

### 5. Billboards – Static

**Purpose:**

For static (non-digital) inventory such as printed billboards or posters.

**Data points:**

- Billboard Name *
- Location and Size
- Orientation and Lighting (if applicable)
- Associated Agreement / Owner

**Why it’s important:**

Static assets can be tracked alongside digital ones for unified inventory and revenue reporting.

### 6. Players – Digital

**Purpose:**

Details the physical or virtual players connected to your screens.

**Data required:**

- Player ID *
- Linked Screen Name *
- Location / Venue
- Player Type / Software Version
- IP Address / Hostname (if known)

**Why it’s important:**

Each player represents a live device in your network. This data allows DoohClick to map playout data accurately and manage network connectivity.

### 7. Users

**Purpose:**

Lists all personnel who will access the DoohClick platform.

**Data required:**

- Full Name *
- Email Address *
- Department / Role (Operations, Sales, Admin)
- Access Level (e.g. Administrator, Editor, Viewer)

**Why it’s important:**

Ensures every user has the correct permissions and visibility. This step supports secure access management and GDPR compliance.

### 8. Branding

**Purpose:**

Customises how your DoohClick instance looks and feels.

**Data required:**

- Logo files (.png or .svg)
- Primary brand colour (hex code)
- Optional secondary colour and favicon

**Why it’s important:**

Branding data personalises your platform, maintaining consistency with your company identity and customer-facing materials.
