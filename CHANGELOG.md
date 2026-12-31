# Changelog

## v1.7.1

- New: "Launch into the same server as your other accounts" (Settings > Game, on by default). When you launch an account while others are already in game, it joins the server they're in instead of using your game link: a public server by its id, or a private server by its access code if the new account has access. If they're split across servers, it picks the one most of them are in. If it can't get in, the next rejoin uses your game link as usual.
- New: "Bring all accounts to this server" in each account's ⋯ menu. It closes and rejoins your other running accounts into that account's server (public, or private if they have access), after asking you first. Accounts already there are left alone.
- New: "Join a server link…" in each account's ⋯ menu. Paste a server link (roblox://…gameInstanceId=…), a private server link or a game link, and that account joins it, or all your running accounts if you choose. Your saved game link doesn't change.
- New: "Server link" button on each account on the phone page. It gets the link to the server that account is in and copies it.
- New: your phone gets one alert when a new FAAR Manager version is out. You can turn it off under "App updates" in the phone's notification settings.
- New: the daily summary shows rejoins per account, like "Rejoins today: lunarfawnz 3, camiloxd123416 0".
- Fixed: if Roblox couldn't be reached, "Copy server link" crashed instead of showing its "Couldn't reach Roblox" message.

## v1.7.0

- New: "Rejoin the same server" (Settings > Game, on by default). While an account is in game, the app notes which server it's in every couple of minutes. When it needs to rejoin, its first try goes back to that exact server instead of a random one. That works for public servers, and for private servers your account can see on the game's Servers page (your own, or a friend's you have access to), even if you joined without a link. If that server is full, closed or won't let you in, the next try joins normally a few seconds later, without the usual retry wait. If the server shut down (error 256 or 288), it skips straight to a normal join.
- New: "Copy server link" in each account's ⋯ menu. It copies a link to the exact server that account is in (like roblox://experiences/start?placeId=…&gameInstanceId=…), so a friend can join you there by pasting it into their browser's address bar. For a private server it uses the server's access code instead (the same one the Servers page Join button uses), because Roblox refuses joins to private servers by server id (error 524). Private server links only work for people who already have access.
- New: each account card shows its last rejoin and why, like "Last rejoin: error 277, 2h 01m ago", so an account that keeps dropping stands out. It's hidden after 24 hours.
- New: click the version number at the bottom of the sidebar ("What's new") to see the full changelog in the app. It's included in the app, so it works offline.
- Fixed: the "Update to vX.X.X" pop-up cut the patch notes off after a few lines. It's now a scrollable window with the full notes, and if you skipped versions it shows the notes for every version since yours, newest first.

## v1.6.5

- Fixed: a character's star row over a red background (like the Hell's Gates event floor) could be read as a red mutation tag, or as an unreadable "Mutated" tag. When the star row sits right on top of the slot, the app now knows there's no tag, whatever colour is behind it. This also skips the slow text reader for those slots.
- Fixed: after a character was put away "blind" at the end of Hallow's Eve (because the hotbar couldn't be read), nothing checked that it really went away. A character left out could then be mutated by the next event, like Heaven's Collide turning it Gold. For 3 minutes after a blind put-away, the app now keeps watching that slot, even on a fainter read, and puts the character away within about 2–3 seconds if it's still out, even while the next event's banner is being read. Your phone gets a message when that happens.
- Changed: while another event is on (like Heaven's Collide or Hell's Gates, which can mutate a held character), a character that's clearly out is put away within about 2 seconds of being seen, instead of about 6.
- Fixed: your own Omniscient, Apex and Transcendent catches could get the wrong odds (like "1 in 5,640,000" for an Omniscient). The game only shows the "With a 1/N Chance!" line for your own God catches, so the reader was picking up another tier's line from the Current Chances list on the left. It now ignores that list when reading catch messages, and only takes odds written right after "with a".
- New: your own catches get their odds from the Current Chances list instead, using the line for the tier you caught (like "Omniscient = 1/524,000"). A number is only used when two reads agree and it fits between the tiers above and below it; otherwise the catch just has no odds.
- Changed: the clip hotkey is pressed as soon as the "You have caught" message shows up (plus your clip delay), instead of only after the app has finished reading the catch. Before, it could press it over a minute late.
- Changed: a catch is finished as soon as the name read matches a known character, instead of always needing 3 clean reads of the small catch box. Before, own catches could take up to 100 seconds to be reported.

## v1.6.4

- New: GitHub and Discord buttons at the bottom of the sidebar that open the FAAR Manager GitHub page and the Discord server.
- New: the Discord status has a second button, "Join the Discord".
- New: "Refresh profile picture and name" in each account's ⋯ menu. It fetches the account's current Roblox avatar picture and name, so a changed avatar shows up without removing and re-adding the account. The app also does this for every account by itself when it opens.
- New: quiet hours for phone alerts (Settings > General), like 23:00-08:00. During those hours your phone doesn't get "Needs you" or disconnect alerts. Rare catches, Dracula and the daily summary still come through, and everything still goes in the activity log.
- New: the daily summary lists that day's rare catches by name, with the tier, odds and account.
- New: "Report a problem" button on the Activity log page. It saves a zip to your Downloads folder with the end of the activity log, your settings (without links, webhooks or logins), the app version and your last Test detection pictures, ready to send.
- New: the phone page shows the odds on rare catches and how long each account's window has been running.
- Changed: the catch watcher and the automation now share their screenshots of each window instead of each taking their own, so Roblox draws fewer extra frames. That means less CPU and GPU use, especially with many accounts.
- Changed: reading Hallow's Eve mutation tags is faster. The text reader now stops as soon as two passes agree, instead of always running every pass first.
- Changed: the phone page only redraws a section when something in it changed, which saves a little phone battery.
- Fixed: a character with levels (one that always shows "Lvl. 3" or similar on its slot) could be read as held when nothing was held. The "Lvl." text now only backs up a held slot that also shows some of the blue border.
- Fixed: a held character on the last hotbar slot wasn't seen as held when bright blue water was right next to it.

## v1.6.3

- Fixed: the app could get stuck reading the hotbar at the wrong size (Test detection showed something like "HUD size 0.43"), so held slots and mutation tags weren't read. It now checks the normal size every time and drops a learned size that fits worse.
- Fixed: an unmutated character's star row could be read as an unreadable mutation tag ("Mutated") when the stars weren't orange, like purple stars over bright water.
- Fixed: a slot could show as held when nothing was held, when the hotbar sat over bright blue water. A slot now only counts as held when its own border turns blue.
- Fixed: a star row split up by bright water could still be read as "Mutated".
- New: search box on the Catches page. Type a character or account name to only show those catches; it works with the tier tabs.
- New: Export button on the Catches page. It saves all your catches to a spreadsheet file (CSV) in your Downloads folder, with the time, account, tier, name and odds.
- New: catches remember their odds ("1 in 77,401"), shown on the Catches page and in the export.
- New: each account card shows how long its Roblox window has been running ("Running for 3h 05m"), so a window that keeps rejoining stands out.
- New: Copy buttons on Test detection results, on the PC and on the phone, so you can paste the result instead of sending a screenshot.
- Fixed: switching tabs on the Catches page froze the app for a moment. Cards are now kept once they are built, so switching tabs is instant, and new ones are built a few at a time.
- Fixed: Test detection on the phone often didn't show the picture or the result, because the page refreshed while the test was running. The picture now shows right under the result.
- Fixed: the odds reader could glue extra digits onto the odds (like "1 in 536,000402120"). Odds are now only kept when they're a properly written number, and any extra digits are cut off.
- Fixed: Test detection could show a slot as held when the real run wouldn't, because it skipped the "Lvl." check for your character slots.

## v1.6.2

- New: a warning bar on the Accounts page when the text reader (Tesseract) isn't installed, with an install link and a "Check again" button. Without it, catch names, Hallow's Eve tags and OUT OF STOCK can't be read and catches aren't shared.
- New: shared catch posts in the FAAR channel show which app version sent them, so posts from people who haven't updated stand out.
- Changed: running from source, the update button now updates to the latest release instead of the newest code on GitHub, so everyone gets the same tested version.
- Fixed: PCs without the text reader (Tesseract) kept posting fake nameless catches (like an "Apex catch" on an event screen) to the shared FAAR channel, because nothing could check them. Those catches are still noted on that PC but no longer shared. The log says why.
- Fixed: updating the exe could fail with "Permission denied" when FAAR Manager.exe sits on the Desktop or in OneDrive (Windows' ransomware protection or OneDrive syncing blocks the download there), and could also fail for folder names in other languages (like "Рабочий стол"). Updates now download into the app's own data folder first. If Windows still won't let the new exe in, the old one starts again and the folder with the new exe opens, so it can be copied over by hand.
- Fixed: with Mute on for an alt, other Roblox windows could start muted too (Windows remembers mute for the whole Roblox program). Each window's sound is now set once the app knows which account it is: Mute accounts are muted, the rest are unmuted. A mute you set yourself in the volume mixer afterwards is left alone.
- Fixed: the arrow on the "Update to v…" button showed as an empty box.

## v1.6.1

- Fixed: a dark-blue or red scene could still be reported as a rare catch with no name (like an "Apex catch" on a night plot). Every real rare catch shows a catch message, so a cutscene look with no catch message at all is no longer reported. The log says so, and its frames are kept (marked "unconfirmed") in case it was real.
- New: set the clip hotkey by pressing it. Click Record next to "Clip hotkey" in Settings > Clipping and press the keys (like Alt+F10); Esc cancels and Clear turns it off. F8 and F9 can't be used, since they pause and stop the app.

## v1.6.0

- New: Discord status. Your Discord profile shows "Playing FAAR Manager" with how many accounts are running and how long automation has been on (Settings > Daily summary and Discord, on by default). Needs the Discord app open on the same PC. Account names are never shown.
- New: tabs on the Catches page: All, then one per tier you've caught (God, Omniscient, Apex, Transcendent...), each with its count. A tier's tab appears with its first catch.
- New: when a catch cutscene starts and a clip hotkey is set, the app brings that account's window to the front and keeps it there until the clip is taken (other accounts' clicks wait a moment). Some clipping software, like Medal, only records and clips the focused game.
- New: Mute switch on each account. It mutes that Roblox window the same way the volume mixer does, so only your main makes sound. Turn it off to get the sound back, and closing the app unmutes the windows it muted. (It uses the pycaw package: the exe has it built in, and run.bat installs it by itself.)
- New: choose which tiers press the clip hotkey (Settings > Clipping), like Apex and Transcendent only.
- New: catch stats on the Catches page. For each account and tier it shows the number of catches kept, plus how many came today and this week, and how often each tier comes on average.
- New: rebirth estimate. Accounts with Auto rebirth show "Next rebirth in ~25 min" (or "Rebirth ready") on their card and on the phone page. It's worked out from the cash readings and the last rebirth cost the app read, and that cost is remembered across restarts.
- Fixed: on a smaller app window, the account switches (Anti-AFK, Auto ability, Rejoin, Tile...) were cut off at the edge. They now wrap onto a second row (or more) when there isn't room, so every switch can be reached.
- New: each account can have its own FPS cap (⋯ → Account settings → "Cap this window's FPS at"), like 60 on your main and 15 on the alts to save CPU. The app writes it into Roblox's settings right before that account starts or rejoins. If the previous window had a different cap and is still opening, the app waits for it first so each window gets its own. Accounts without their own cap use the one in Settings > General. Key presses are held long enough for each window's own FPS.
- New: "Save catch frames" button on the Catches page. It puts the frames the app saved from catches it couldn't name (plus the end of the activity log and the app version) into one zip in your Downloads folder and opens the folder, so it's easy to send.
- New: clip hotkey (Settings > Clipping). If you use clipping software (Medal, ShadowPlay, AMD ReLive, OBS replay buffer, Game Bar...), enter its "save clip" hotkey, like alt+f10. The app presses it a couple of seconds after a God, Omniscient, Apex or Transcendent catch is reported. Set the clip length in your software to about 2 minutes so the whole cutscene fits.
- Fixed: Celestial catches were reported as Apex catches (with no name). The Celestial cutscene's dark-blue starfield looks like Apex's, and the "You have caught [Celestial]" message was ignored because the app didn't know that tier. When the catch message says Celestial, the catch is now dropped and the log says so. Its frames are still saved (marked "was_celestial"), so the two cutscenes can be told apart by look later.

## v1.5.3

- New: the start-up picture shows what's loading: the files being unpacked, then a small progress bar with each step (OpenCV, the text reader, the app, the window).
- New: God catch names are read. God catches don't show the "You have caught" box, only the big "You Have Caught [God] Name With a 1/N Chance!" text in the middle of the screen, which the app now reads too.
- Fixed: a catch could be named by its first word only ("Ame" instead of "Ame Chan") when the catch box wrapped the name onto a second line. A first word now counts as the full name of that tier's character.
- New: catch notifications include the odds (like "1 in 77,401"). After reading the name, the app waits a little for the big text with the "1/N Chance" to show up.
- New: the daily summary shows each account's cash per hour.
- New: "Tell me when an account stops earning" (Settings > General, 60 min by default). If an account's cash hasn't gone up for that long, you get a "Needs you" notification: it may be in the lobby, off its spot or stuck behind a pop-up.
- New: the phone page shows your 3 newest rare catches, with a Show all button that opens the rest (up to 100) in a pop-up.
- New: Test detection from the phone. Each account on the phone page has a Test button that shows what the app sees, with the picture.
- New: change the app's settings from the phone remote. Tap Show settings on the phone page (and Hide settings to fold them away again); each section has its own Save button, with the same checks as on the PC. The Discord webhook link stays PC-only.
- Fixed: cash per hour sometimes showed a huge number (like 80Sx/hour). A single misread of the cash on screen counted as a giant gain. Readings that jump way up and straight back (or way down and straight back) are now ignored, in the per-hour number and the chart.
- Fixed: a false Transcendent catch could be reported during Hell's Gates when the rebirth menu (or the Robux pop-up the game shows when you can't afford a rebirth) dimmed the red screen. A catch cutscene now only counts when the SHOPS and PLOT buttons at the top are hidden, as they are in every real cutscene.
- Fixed: the new Forgotten Ruins event was named "Heaven's Collide" in the log. It's now recognised by name. Like other events that aren't Hallow's Eve, no character is held for it.
- Fixed: a "Couldn't lower this client's priority" warning could show for a Roblox window that had just closed or was restarting. It now only shows when Windows really refuses.

## v1.5.2

### Hallow's Eve
- Fixed: the hotbar couldn't be found on some setups, so the held character couldn't be read for Hallow's Eve. This happened when the hotbar was mostly potions or bright character art, or when the game drew it at a different size than expected (big or maximized windows, laptops with display scaling). The app now finds the hotbar by its slot frames and works out its real size by itself.
- Fixed: if the hotbar couldn't be read after holding a character for Hallow's Eve, the character was left out after the event ended, where other events could mutate it. The app now remembers the hold, presses that slot once more to put it away near the end of the event (or straight after it ends), and sends a "check this account" notification.
- Fixed: on a dark background (night, deep water), an unmutated character's star row could be read as a mutation tag, so the slot showed as "Mutated" and was skipped. On very dark backgrounds, real tags (like [Slime] or [Gold]) are now read from their coloured letters, since their black outline blends into the background.
- Safer clean-up outside Hallow's Eve: a character is only put away after its slot has clearly looked held for 6+ seconds with the whole hotbar visible, so a misread can't take a character out. The log now says plainly when a slot was pressed and how to undo it if needed.

### Catches
- Fixed: rare catch names sometimes ended in an extra "l" (like "Cinderial") or were cut short. Names are now matched against the list of every God, Omniscient, Apex, Transcendent and Paradox character, so the real name is used.

### App
- Faster start: the exe is smaller (unused parts of Tesseract and OpenCV left out), shows a start-up picture straight away, and builds the other pages in the background after the window opens.
- Smoother app window: only the page you're looking at is drawn, so maximizing, resizing and switching pages no longer lag or show bits of other pages. The Catches page shows the newest 30 with a "Show more" button.
- Smoother scrolling on long pages, and the How to use page is now one scrolling text.
- Fixed: pinning FAAR Manager.exe to the taskbar opened the app as a second, separate taskbar button. The open app now sits on the pinned button.
- Test detection now shows the window size, HUD size and how many hotbar slots it found, and saves the full-size picture it tested (in the test_detection folder next to your settings) to help fix wrong readings.

## v1.5.1

- Fixed: Roblox's dark loading screen after a rejoin could be mistaken for the Apex cutscene. Loading screens are now ignored, and catch detection waits until the game has loaded.
- Rare catch names no longer get an extra letter on the end (like "Exodial" for Exodia or "Ada Smasherl" for Ada Smasher): the "!" after the name is recognised properly.
- The big "Has just Caught" announcement now also matches your Roblox display name, not just your username.
- When a rare catch's name can't be read, the frames from that catch are saved in the catch_debug folder (the newest 3 catches are kept) so the name reading can be improved.

## v1.5.0

### New
- Catches page: every God, Omniscient, Apex and Transcendent catch is listed with the account, the time and a screenshot of the reveal. It's on your phone too.
- Daily summary: once a day (you pick the time) your phone gets the day's totals: rare catches, Draculas, rebirths, Selene and Boost buys and rejoins. Today's totals are also shown on the Catches page and your phone.
- Frozen window restart: with Rejoin on, a Roblox window that's "Not Responding" for 90 seconds, or whose picture hasn't changed at all for 10 minutes, is restarted. The time can be changed or turned off in Settings → General.
- Settings for one account: ⋯ → Account settings lets an account use its own Selene and Boost items, Hallow's Eve slots, rebirth timer and mutation, while the rest follow the shared Settings.
- Pause one account: ⋯ → Pause this account only (or the Pause button on your phone) stops the automation on just that account.
- Phone remote: pause/resume single accounts, today's totals, the rare catch history with screenshots, and each account's cash with a cash-per-hour chart.
- Rare catch names are also read from the big "<player> Has just Caught <name> With a 1/<odds> Chance!" announcement when it names your own account. God catches only show this, and for the other tiers it's a backup if the "You have caught" box doesn't show. The odds are added to the notification.

### Changes and fixes
- Rare catch switches are listed in rarity order: God, Omniscient, Apex, Transcendent.
- Shop items the app can't recognise by their picture are now named from the title on their card, so new or unusual items (like the fertilizers) aren't skipped as "other".
- Fixed: a shop card that was half hidden under the top of the list could be marked as an unknown item and then skipped for the rest of the visit, even after scrolling showed it fully. It's now looked at again once it's in view.
- When an item really can't be recognised, the log now says what its title reads instead of just "other".

## v1.4.3

- New: Transcendent catch notifications. The app spots the Transcendent cutscene and reads the character's name like the other rare catches, with its own switch under Phone remote → Notify me about (on by default).
- The tier in a rare catch notification now comes from the "You have caught [Tier]" message when it can be read, so a cutscene that looks like another tier for a moment is still reported correctly.
- Selene's fertilizers are now told apart by where they sit in the shop when their names can't be read, so a fertilizer is no longer skipped as "unknown" in the newer shop layout.
- If an in-app update ever fails, the error message now shows properly instead of causing a second error.
- Small clean-ups and speed tweaks.

## v1.4.2

- Hallow's Eve now looks at the hotbar before holding anything. A character that already has a mutation tag is skipped without being pressed, so it no longer holds an already-mutated character and then reports it as a new mutation.
- Mutation tags are now spotted by their shape instead of only by reading the text, which works in small windows and on any background (water, floor, plot). The name is still read when possible.
- Dracula is only counted when the tag is red, so another mutation can't be miscounted as Dracula. A red tag that can't be read is logged as "could be Dracula" instead of being guessed.
- When the game draws the event banner lower than usual (under the Shops / Plot / Fishing buttons), the event name and timer are now still found.
- If the held slot can't be seen for a moment (small window, or the fishing bar over the hotbar), the app keeps watching the character for a mutation instead of giving up for the whole event. It only stops after 2 minutes of an unreadable hotbar, and it still never presses blind.
- The "different event" safety stop now needs 3 unexpected mutations instead of 2, so one misread can't end Hallow's Eve early.
- Fertilizers in Selene's shop are no longer mistaken for being in stock. Their "x1.25 Food" / "x2 Food" lines sit where other items show their stock count; now only "OUT OF STOCK" or a real "x Left" count is believed for them, and if neither can be read it makes at most 3 careful clicks.
- Rare catch notifications are more reliable: windows are now watched for cutscenes on their own, about once a second, so a shop visit, rejoin or slow check on another account can no longer make one get missed. Two rare catches close together on the same account are both reported, and each notification now says what time the catch happened.
- Rare catch names are read more reliably. The "You have caught" message types itself out letter by letter, so the app now keeps reading it until it's finished (no more cut-off names), picks the reading most frames agree on, and no longer mistakes the "!" after the name for a letter.

## v1.4.1

- Selene now sells Big Fertilizer and Huge Fertilizer under her potions. Both are recognised and can be switched on or off in Settings → Selene items (on by default).
- Selene's shop now closes after the fertilizer row, so the new items are no longer missed.
- New phone notifications for rare catches: God, Omniscient and Apex. The app spots each tier's cutscene and reads the character's name from the "You have caught" message. Each tier has its own switch under Phone remote → Notify me about, and the catch is written in the Activity log too.

## v1.4.0

### New
- **How to use page.** A new **❓ How to use** page in the app explains every feature, setup step and common problem, so you don't need Discord or GitHub to learn it.
- **Join Event and Daily Rewards pop-ups are cleared by themselves.** Join Event is closed with its X; Daily Rewards is claimed (only when its button really says Claim). Both used to block E and clicks, which could make Selene visits and rebirths quietly fail.
- **Rebirth only when you can afford it.** The app reads your cash and the rebirth cost, and doesn't open the rebirth menu (or trigger the "not enough cash" Robux pop-up) until you can rebirth. It remembers the next cost after each rebirth. If the numbers can't be read it falls back to the old way. Setting: **Only open the rebirth menu when you can afford it** (on).
- **Cap Roblox's FPS.** Writes Roblox's own "Maximum Frame Rate" before each launch, which saves a lot of CPU. 30 is a good AFK value; 0 puts Roblox's own setting back. Key presses automatically last long enough for that FPS.
- **Restart each Roblox every N hours** (off by default) to free the memory Roblox piles up over long AFK runs. It waits until the account isn't busy with Hallow's Eve, Selene, a rebirth or a pop-up.

### Selene
- **Selene by the clock.** She's only in town for 5 minutes from every :00 and :30, so the app only looks for her then, and doesn't start a new visit in her last 50 seconds so nobody gets cut off. Setting: **Only look for her while she's in town** (on).

### Hallow's Eve
- **Smarter "put away before the end".** The lead time now grows with how many accounts are holding a character and how long a press really takes (up to 45 s), so the last account isn't late. Accounts in small windows use the timer read on another account in the same event.
- **Safer held-slot reading.**
  - The selection frame has to be a thin line around one slot, so blue floor or water around the hotbar no longer counts.
  - On bigger windows, the blue "Lvl." text that only shows on the held character is used as a second check.
  - For a few seconds after a press, readings are ignored so game lag can't cause a second press.

### Rejoin
- An account counts as back in game when its hotbar shows up, not only when the Shops button is visible.

## v1.3.3

### Anti-AFK (fixed)
- **Anti-AFK never ran for accounts with Auto ability on.** The ability check runs every few seconds, and the app counted each check as "activity" even when no key was pressed, so the anti-AFK timer never ran out and Roblox kicked the account after 20 minutes. Now only real key presses and clicks count, so anti-AFK kicks in on time.

### Auto ability (fixed)
- The marked ability button is now also found on windows of a different size from the one you marked it on.
- If the button hasn't looked ready for 5 minutes, the log says so (with how green it looks) and tells you to mark it again, instead of silently never pressing.

### Hallow's Eve (fixed)
- **The hotbar really doesn't have to be full now.** Roblox shrinks the hotbar and centres it when you have fewer items, but the app always looked where a full 10-slot hotbar would be, so with fewer items it read (and pressed) the wrong slots. It now finds the hotbar on screen, counts how many slots it has, and skips any character slot you listed that's empty.
- **No more random number-key presses.** Blue floor or water showing where the hotbar should be (for example while the fishing bar covers it) could look like a held character, so the app kept "putting away" slots that weren't held, which picked them up instead. The held-slot check now looks for the real selection frame around one slot and ignores blue that covers everything.
- When no Hallow's Eve is on (or a different event is), a character in hand is put away within about 2 seconds: the hotbar is checked every second and two looks in a row have to agree. If one press doesn't change anything, that slot isn't pressed again for 15 minutes.
- A slot is never pressed twice in a row unless the hotbar can clearly be read; if it can't, the app stops pressing for that event and says so.
- **Every event is logged by name:** Hallow's Eve, Heaven's Collide, Solar, Hell's Gates and Slime Rain. Anything other than Hallow's Eve is treated as "not Hallow's Eve": no character is held, and a held one is put away.
- The banner title is read better on small windows (tested down to about 540 px wide).

## v1.3.2

### Launching
- **Windows are now matched by the account that's actually logged in.** FAAR reads Roblox's own log file for each window to see which account it is, and links it automatically, even if the launch already timed out or you opened Roblox yourself. Checked every 5 seconds.
- **New: Link an open Roblox window.** If an account doesn't pick up its window, open its ⋯ menu → **Link an open Roblox window**, click **Show** to check which window is which, then **Link**.
- Waits up to 5 minutes for a slow window instead of 100 seconds (you can still Cancel), and keeps launching the other accounts meanwhile.
- If no window can be matched, the log now lists every Roblox window FAAR can see, to help track down why.

### Low RAM
- **New (off by default): restart a Roblox before your PC runs out of memory.** Turn on **Restart Roblox when the PC runs low on RAM** in Settings. When free RAM stays below the limit (1000 MB by default), the Roblox using the most memory is closed and launched again (at most one every 3 minutes). With it on, if memory does run out, the biggest Roblox is restarted straight away.
- Rejoins now wait (up to 2 minutes) for enough free RAM before reopening Roblox, so a crash from low memory doesn't turn into another crash.

## v1.3.1

### Fixes
- **Windows not being picked up.** If an account has waited 15 seconds and no Roblox of its own has started, it now takes over an open Roblox window that isn't linked to any account (for example one left over from an earlier launch) instead of sitting on "Waiting for window".
- **Running out of RAM.** If your PC runs out of memory, FAAR Manager now says so in one clear log line (showing free RAM and how much FAAR itself is using), sends a "PC out of memory" phone notification, and keeps going instead of flooding the log with errors.
- **Closing or minimised windows** no longer cause "Assertion failed" errors, and an account whose window is gone isn't counted as failing and rested.

## v1.3.0

### Phone remote (new)
- **Control FAAR Manager from your phone.** Install it to your home screen like an app: start, pause and stop automation; launch, close and rejoin accounts; flip each account's switches; see a screenshot of any Roblox window; see the Hallow's Eve counter; and read the activity log.
- **Notifications on your phone** for: Dracula got, things that need you (SACRIFICE pop-up, a stuck Robux pop-up, rejoins failed or stopped), disconnects and rejoins, and automation stopped or the app crashed. Each one can be switched off.
- **Private by design.** It runs over your own Tailscale network (free), so nothing is opened to the internet. Phones need a PIN, 5 wrong PINs lock sign-in for 5 minutes, and you can sign out every phone from the PC. Roblox logins never leave your PC.
- Set it up from the new **📱 Phone remote** page: install Tailscale on the PC and phone, set a PIN, turn it on, click **Set up Tailscale link**, open the link on your phone and add it to your home screen. iPhone needs iOS 16.4+ for notifications.

## v1.2.1

### Hallow's Eve
- **The hotbar no longer has to be full.** "First/Last character slot" is replaced by **Character slots**: list them like `2-4` or `3,4,6,9` (`0` = slot 10). Your old range is filled in automatically.
- **Skips characters that already have a mutation.** When the event starts it holds the first character with no mutation yet and skips potions and mutated ones.
- **Moves on as soon as a character gets a mutation.** Dracula (or the mutation you set) is counted; any other mutation swaps to the next unmutated character right away.
- **Puts the character away 4 seconds before the event ends.** It reads the event's countdown so a last-second catch can't mutate it (needs a window about 1500 px wide or bigger to read the timer; smaller windows put it away when the banner goes). Adjustable in Settings, 0 = off.
- **Wrong-event failsafe.** If two characters get mutations Hallow's Eve never gives, it stops, puts the character away and doesn't count that event.
- **No more accidental double presses.** Pressing a slot toggles it, so after a press it now waits until the hotbar shows the change twice in a row before doing anything else, and only presses again after a few seconds with no change, ending with a long press if the game keeps missing it.
- **Stray characters.** A character left in hand when no event is running is put away only after two looks agree, so one misread can never pick a character up.
- **Event counter.** Saved per account: events since your last Dracula, total events and total Draculas. Every event ends with a log line saying what happened to each character it held.

### Low FPS
- New **Roblox FPS limit** setting. If you cap Roblox's FPS to save CPU, set it here and every key press and click (hotbar, auto ability, shops) is held long enough for the game to notice it.

### Launching
- **Launch all is much faster.** Accounts start a few seconds apart and load side by side instead of waiting for each window to open.
- **Windows are matched to the right account** even when they open out of order, so you no longer get stuck on "Waiting for window".
- **Cancel.** While an account is loading, its button turns into **Cancel** so you can skip it and move on.
- "Seconds between launches" now defaults to 6. If you still have the old 12, lower it in Settings.

### Shops
- **Scrolling through the Boost and Selene shops is at least twice as fast**, without skipping rows.
- **Selene's shop closes as soon as her bottom row is done** (Sinister and Lucrative Realization) instead of scrolling into empty space.

### Auto-rejoin
- **Much more reliable after "Disconnected" (error 256, 277...)**, including on small tiled windows. It now also reads Roblox's own log files to spot disconnects.
- **Keeps retrying if the server isn't back yet** (5 tries over about 5 minutes) instead of giving up.
- New setting: **Also rejoin if Roblox closes or crashes** (on by default). Use the app's Close button to close an account for good.
- An account stops rejoining after 5 rejoins in 30 minutes, so it can't get stuck in a loop.
- When every account gets kicked at once, they rejoin one at a time.

### Other
- Fixed auto-update failing with "Failed to load Python DLL" when the app restarted itself.
- `build_exe.bat` now keeps all its build files in `%LOCALAPPDATA%\FAAR Manager\build` instead of the app folder.

**Updating with the built-in updater from an older version:** if you see "Failed to load Python DLL" once after updating, just open FAAR Manager again. It's fixed from this version on.

## Standalone .exe

- **Build to a single `.exe`.** `build_exe.bat` packs the whole app into one `dist\FAAR Manager.exe`
  you can upload as a GitHub release. No Python install needed to run it.
- **Tesseract is bundled inside the exe.** People who download your release don't have to install
  anything else — the text reader and its English data are packed in. (You only need Tesseract
  installed on the PC you build on.)
- **New app icon.** A fish-and-sparkle icon on the exe, the window and the taskbar, replacing the
  default Python icon.
- **Keeps its data next to the exe.** Accounts, settings and logs live in a `data` folder beside the
  exe, so it carries over between updates.

## Smoother, faster UI

- **Faster to open.** Only the Accounts page is built at startup; the other pages and the graphics
  setup now load quietly just after the window appears, so it opens quickly.
- **No more black flash when switching pages.** Pages are kept loaded and switched instantly instead
  of being torn down and rebuilt each time.
- **Less flicker.** Account cards only redraw when something actually changes, instead of every
  second.

## Other languages

- **Stock reading now works in any language.** The app reads the in-stock count (the "xN" tag, like
  `x2 Left!` or `x1 restantes!`) instead of English words, so it works whatever language the game is
  in. It also ignores the "2x Rainbow" catch-message spam that floats over the shop.
- **Sold-out detection in more languages.** Recognises the sold-out label in several languages
  (English, Spanish and more), on top of the xN reading.
- **Drop-in language packs.** Any `<lang>.traineddata` added to the `tessdata` folder is used
  automatically, and gets bundled into the exe when you build.

## Rename

- The app is now **FAAR Manager** / *Fish an Anime RNG Multi Account Manager* (title bar, window and
  taskbar).
