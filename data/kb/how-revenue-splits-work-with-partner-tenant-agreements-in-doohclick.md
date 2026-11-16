---
title: How Revenue Splits Work With Partner Tenant Agreements in DoohClick
subtitle: 'Summary: This article explains how revenue splits are calculated between the Main Tenant and Partner Tenant in DoohClick. It covers where the split applies, how Net values are used, and what happens when Additional Services or discounts are included in the proposal.'
url: https://customers.doohclick.com/knowledge-base/how-revenue-splits-work-with-partner-tenant-agreements-in-doohclick
category: Understanding
subcategory: Financials
keywords:
- Agency
- Agreements
- Finance
- Main Tenant
- Partner Tenant
- Pricing
- Sales
last_modified: '2025-11-21'
language: en
images: 0
tables: 0
words: 562
---

# How Revenue Splits Work With Partner Tenant Agreements in DoohClick

Summary: This article explains how revenue splits are calculated between the Main Tenant and Partner Tenant in DoohClick. It covers where the split applies, how Net values are used, and what happens when Additional Services or discounts are included in the proposal.

#### What Is a Revenue Split?

A **Revenue Split** determines how income from a booked campaign is shared between:

- **Main Tenant** → owner of the inventory
- **Partner Tenant** → sales house or distributing partner

Revenue splits are defined inside each **Partner Tenant Agreement**, and they apply only to the inventory included in that agreement.

Example:

- 50% Main Tenant
- 50% Partner Tenant

#### Where in the Pricing Flow Does the Split Apply?

DoohClick calculates revenue splits on **Net3 (Net Net Price)**:

### Revenue Split is ALWAYS based on Net3, which means:

Net3 =

**Gross Price**

– Standard Discount

– Agency Discount (if any)

– Special Agency Discount (if used)

– Included Additional Services (if “included”)

Excluded Additional Services do **not** affect the split.

This ensures:

- Transparent income distribution
- Accurate financial reporting
- Consistent calculations across tenants

#### Important Rules for Revenue Splits

### ✔ Split applies only to Net3

This ensures both tenants share revenue fairly after all commercial deductions.

### ✔ Excluded Additional Services are not shared

These are billed on top and do not form part of income split.

### ✔ Included Additional Services are shared

If the cost is marked as “Included,” it is part of the Net3 calculation and therefore part of the split.

### ✔ Split applies per screen

If an order contains multiple screens with different agreements, DoohClick splits revenue **per screen**, not per order.

### ✔ Only shared inventory generates split

Screens not included in the agreement are 100% Main Tenant revenue.

#### Example Calculations

### Example 1: Simple 50/50 Split, No Agency

- Gross Price: 100,000
- Discount: 30%
- Net3 = 70,000

Revenue Split:

- Main Tenant: 35,000
- Partner Tenant: 35,000

### Example 2: Split With Agency Discount

- Gross Price: 100,000
- Standard Discount: 30%
- Advertiser Discount: 5.2%
- Net3 = 66,360

Revenue Split:

- Main Tenant: 33,180
- Partner Tenant: 33,180

### Example 3: Split With Additional Services (Included)

- Included Services: 1,500 + 10,000 = 11,500
- Gross Price: 100,000
- Standard Discount: 30%
- Net3 = (100,000 – 30,000 – 11,500) = 58,500

50/50 Split:

- Main Tenant: 29,250
- Partner Tenant: 29,250

Excluded services such as Technical Cost or Measurement **do not** enter Net3 and therefore do not affect the split.

#### Minimum Guarantee and Splits

If the agreement includes a **Minimum Guarantee**, it functions as follows

- The Main Tenant receives at least the guaranteed amount.
- If the split calculation exceeds the guarantee, the split applies normally.
- If revenue is lower, the guarantee still applies.

The Partner Tenant does **not** receive part of the Minimum Guarantee.

#### Where You Can See Revenue Splits

You can see how revenue is allocated in:

### ✔ Monthly Revenue Reports

Shows Net3 per screen + partner share.

### ✔ Screen Turnover

Shows revenue, contribution margin, and screen results per tenant.

### ✔ Orders

Order view includes which agreement applies and whether splits are active.

### ✔ Partner Reports (Excel)

Exportable summaries show per-screen and total split amounts.

#### Common Scenarios

### Scenario A: Partner sells your screen through a proposal they created

Split applies normally based on Net3.

### Scenario B: Main Tenant sells on behalf of Partner Tenant

If the screen belongs to the partner, the split applies **in reverse.**

### Scenario C: Multiple screens with different agreements

Each screen generates its own split according to its respective agreement.

#### Conclusion

Revenue splits in DoohClick are designed to be transparent, accurate, and consistent.

They are always based on **Net3**, applied **per screen**, and only affect **included** commercial values.

This ensures that both Main Tenants and Partner Tenants receive their correct share for every booked campaign.
