# FAAR Manager Privacy Policy

_Last updated: December 10, 2026_

FAAR Manager ("the app") is a free, open-source Windows app made by Lunar (GitHub: lunarfawnz). This page explains what the app does with your information. The short version: almost everything stays on your PC, and nothing is collected by the developer.

## What stays on your PC

The app keeps its files in `%LOCALAPPDATA%\FAAR Manager` on your computer:

- **Roblox login cookies** for the accounts you add. They are encrypted with Windows' own protection (DPAPI), so only your Windows user can read them. They are only ever sent to Roblox, to log in and start the game.
- **Settings**, including your Discord webhook link if you set one.
- **Activity log, daily counts and cash readings** (read from your screen).
- **Rare catch history and screenshots**, and frames saved from catches whose name couldn't be read.

The developer never receives any of this. Deleting that folder removes it.

## What the app sends, and where

| Where | What | When |
|---|---|---|
| **Roblox** | Your login cookie, to log in, start the game and look up account names and avatars | When you add, launch or rejoin an account |
| **GitHub** | A request for the latest release (no personal information) | When the app checks for updates |
| **The FAAR community feed** (a Cloudflare relay that posts to the FAAR Discord server) | Your Roblox account name, the catch tier, the character name and a screenshot of the catch | Only for Omniscient, Apex and Transcendent catches (God catches aren't shared), and only while **Share my rare catches in the FAAR Discord** is on. You can turn it off in Settings > Daily summary and Discord. |
| **Your own Discord webhook** | Catch posts, the daily summary and test posts | Only if you enter a webhook link in Settings |
| **Push notification services** (Google, Mozilla, Apple or Microsoft, depending on your phone's browser) | Encrypted notification messages for your phone | Only if you turn on notifications in the phone remote |
| **Tailscale** | The connection between your phone and your PC | Only if you set up the phone remote through Tailscale |
| **The Discord app on your PC** | "Playing FAAR Manager", how many accounts are running and for how long. Account names are never included. | While **Show FAAR Manager on my Discord profile** is on and Discord is open |

Cloudflare, Discord, GitHub, Tailscale and the push services handle data under their own privacy policies. Like any website, they can see your IP address when the app connects to them.

## What the app never does

- It never sends your login cookies anywhere except Roblox.
- It has no analytics, tracking or ads.
- It never sells or shares your information.
- The developer doesn't run a server that stores your data. The community relay only passes catch posts on to Discord and doesn't keep them.

## Your choices

- Turn off **Share my rare catches in the FAAR Discord** to stop community posts.
- Leave the Discord webhook empty, and the phone remote and Discord status off, to keep everything on your PC.
- Remove an account in the app to delete its saved cookie, or delete the `FAAR Manager` folder to remove everything.
- To have a post removed from the FAAR Discord, contact the developer (below).

## Children

The app is not meant for children under 13.

## Changes

If this policy changes, the new version will be posted here with a new date.

## Contact

Open an issue at [github.com/lunarfawnz/faar-afk-manager/issues](https://github.com/lunarfawnz/faar-afk-manager/issues).
