---
title: How To Assign Devices to Virtual Screens Using Hostname, MAC-ID, or Player ID
subtitle: Summary This article explains what to consider about MAC addresses when managing devices on Doohclick’s platform, and how to assign devices to virtual screens when a device’s real MAC address cannot be used.
url: https://customers.doohclick.com/knowledge-base/how-to-assign-devices-to-virtual-screens-using-hostname-mac-id-or-player-id
category: How-to guides
subcategory: Digital Inventory
keywords:
- MAC ID
- Player
- Screens
- Virtual Screens
last_modified: '2026-10-29'
language: en
images: 0
tables: 0
words: 413
---

# How To Assign Devices to Virtual Screens Using Hostname, MAC-ID, or Player ID

Summary This article explains what to consider about MAC addresses when managing devices on Doohclick’s platform, and how to assign devices to virtual screens when a device’s real MAC address cannot be used.

Key considerations

- To assign a device to a virtual screen in Doohclick, use one of three supported identifiers: Hostname, MAC-ID (including a generated/fake MAC-ID), or Player ID.A device can be related to a virtual screen using any of these identifiers:
  - Hostname
  - MAC-ID (including a created/fake MAC-ID)
  - Player ID
- If a fake (generated) MAC-ID has been created for a device, use that fake MAC-ID when assigning the device; the device’s original/real MAC may not work in that case.
- Generated MAC-IDs are sometimes used as a workaround when a device incorrectly reconnects to previously associated screens, or when hardware changes (for example, drive or system board replacements) cause the platform to lose the original device mapping and require remapping to a new identifier.

How to assign a device to a virtual screen

1. Identify one of the following identifiers for the device you want to assign:
   - Hostname (for example, the device’s network hostname on Windows or another OS)
   - The MAC-ID currently associated with the device (this may be a generated/fake MAC)
   - The platform player ID for the device
2. In the Doohclick tenant, navigate to the virtual screen record and enter one of those identifiers in the device association field when creating or relating the device to the virtual screen. Any of the three identifiers (Hostname, MAC-ID, or Player ID) will work for this step.
3. If the device was previously associated with other screens and is not mapping correctly, check whether a generated MAC-ID was created as a workaround (see Key considerations above) and use that generated MAC-ID for the assignment instead of the physical MAC address.

Troubleshooting tips

- If assigning the device using the real/physical MAC address does not work, check whether a fake/generated MAC-ID was applied during installation or remediation; using the applied fake MAC-ID typically resolves the issue.
- If a device is still matching to old screens after reassignment, verify which identifier the platform is expecting (hostname, MAC-ID, or player ID) and try assigning with an alternate identifier.

Conclusion: When managing devices on Doohclick’s platform, you can use hostname, MAC-ID (including a generated fake MAC-ID), or player ID to relate a device to a virtual screen. If a fake MAC-ID was created as a workaround, use that fake MAC-ID for assignments because the original MAC may not function for mapping in that scenario.
