---
title: 6. How to Install and Activate a DoohClick Player
subtitle: 'Summary: This article explains how to install the DoohClick Player software, activate the player inside the DoohClick platform, link it to a screen, and schedule campaigns. These steps must be followed in order for the player to receive content and display campaigns correctly.'
url: https://customers.doohclick.com/knowledge-base/how-to-install-and-activate-a-doohclick-player
category: Onboarding & Getting Started
subcategory: OnBoarding
keywords:
- OnBoarding
- Player
last_modified: '2025-11-25'
language: en
images: 0
tables: 0
words: 374
---

# 6. How to Install and Activate a DoohClick Player

Summary: This article explains how to install the DoohClick Player software, activate the player inside the DoohClick platform, link it to a screen, and schedule campaigns. These steps must be followed in order for the player to receive content and display campaigns correctly.

#### How to Install and Activate a Player

### Step 1: Install the Player Software

1. On the player PC, open **PowerShell** with appropriate permissions.
2. Run the **installation script** provided by DoohClick Support.
   - This installs the DoohClick Player service and required components.

### Step 2: Start the DoohClick Player Application

1. Navigate to:
   **C:\Shell**
2. Start the **Shell** application.
   - This ensures the player starts automatically on reboot.
3. The player will now appear with a **temporary 4-digit number**, which identifies the unactivated device.

### Step 3: Activate the Player in DoohClick

1. Log in to your DoohClick tenant.
2. Go to **Player Manager**.
3. Locate the unactivated player (the one showing the 4-digit ID).
4. Press the **+** icon to activate it.
5. Once activated, the player will appear in the **right-hand column**.
6. Copy the **Player ID** — you will need it for the screen configuration.

### Step 4: Add Screen to the Player Server

1. Navigate to **Player Servers**.
2. Locate the player server you want to assign the screen to.
3. Press **Actions → Edit**.
4. Go to the **Screens** tab.
5. Select the screen(s) you want this server to manage.
6. Press **Save**.

### Step 5: Edit the Screen Information

1. Go to **Screens → List**.
2. Search for the screen you want to attach to the player.
3. Press **Actions → Edit**.
4. Navigate to the **MAC ID / Player ID** tab.

### Step 6: Set the Player Type and Add Player ID

1. Under Player Configuration:
   - Set **Player Type = Mediacast**.
2. Paste the **Player ID** you copied from Player Manager.
3. Set the mode to **Player**, not Emulator.
4. Press **Save**.

### Step 7: Schedule a Campaign to the Player

1. Go to **Campaigns → List**.
2. Look for the option **“Schedule by Screens”** in the top-right corner.
3. Select the screen you want to push a schedule to.
4. Press **Schedule**.
5. The player will now receive the campaign playlist.

#### Conclusion

Installing and activating a DoohClick Player requires completing software installation, activating the device in Player Manager, linking it to a screen, and scheduling campaigns. Once these steps are completed, the player will start receiving content according to the screen’s campaign schedule. If you experience issues during activation, contact **support@doohclick.com** for assistance.
