# Changelog

## 1.4.0
- **Controller push-to-talk:** bind any Xbox-style controller button (bumpers, triggers, stick
  clicks, D-pad...) in Settings, just like a key. (#3)
- Fix: settings such as the push-to-talk key and the silence gate were lost when you closed the
  Settings window with the X. Closing now saves; only Cancel discards. (#1, #4)
- Fix: on small or scaled-up screens the Save button was cut off. Settings now fits the screen
  and scrolls, and all windows follow Windows' display scaling. (#1, #4)
- Fix: "Update now" failed when ChatScribe was in a folder with special letters (ø, é...).
  If yours is, download this version by hand once; later updates work. (#2)
- If settings can't be written to disk, ChatScribe now says so.
- Fix: Caps Lock, Num Lock and Scroll Lock had garbled names in Settings.

## 1.3.2
- Yells go out IN ALL CAPS WITH AN EXCLAMATION POINT! Works for a Yell push-to-talk key
  and for saying "yell, ...". Questions end in "?!". Turn it off in Settings.
- Benchmark only uses Microsoft's built-in voices.

## 1.3.1
- New setting: **Add question marks automatically**. Turn it off and lines only get a
  "?" when you say "question mark" out loud.

## 1.3.0
- **Undo a correction:** right-click a message in History -> "Undo a correction..." and tick
  what ChatScribe should leave alone. It never changes those words again.
- **My words** window (replaces "Word lists"): see and remove words you taught, see and turn
  back on corrections you turned off, or type a word to stop correcting.
- **Emote (/me) key:** pick "Emote (/me)" as a push-to-talk key's channel; the line is sent
  as /me and written emote-style ("waves at you").
- Fix: "Fix a word" refused ordinary phrases like "bad blood" as "too common".

## 1.2.1
- Saying a normal word no longer turns it into a WoW abbreviation: "bow", "hot", "dot",
  "cod", "cos", "los", "ah", "mm" stay words. Spell it out ("b o w") to get BoW / HoT.

## 1.2.0
- **In-app updates:** ChatScribe checks GitHub at startup and offers "Update now".
  It downloads a ~160 MB update (the 1.5 GB GPU runtime is reused when unchanged),
  verifies its checksum, installs and restarts. Settings, learned words and custom words
  are kept. Source checkouts update with git pull. Turn the check off in Settings.
- **Noisy mics:** the silence gate can no longer cut off speech; re-calibrating no longer
  stacks gain (which pushed the gate above the voice); spike-resistant calibration.
- Settings: silence gate slider with live preview on the mic meter.

## 1.1.0
- Packaged Windows build (`ChatScribe.exe`); release zip downloads the model on first run.
- Model loads offline after the first download - no network requests at startup.
- About 30% faster recognition (no unused word timestamps).
- Channel commands only trigger on deliberate commands ("party chat, ...", "tell guild ...");
  "in the raid tonight ..." and "yell if you need help" stay normal chat.
- "+ Add key" asks for the key instead of inventing a Mouse 5 -> Party binding.
- Clipboard restore can no longer paste your previous clipboard into chat.
- Push-to-talk hook survives errors; overlay can't steal focus from WoW.
- Utterances longer than the max length are transcribed instead of lost.
- Fixes: double "??", "Summon 2 Zul'Gurub", readable Settings dropdowns, meter/gate mismatch.

## 1.0.0
- First version: push-to-talk Whisper, WoW lexicon with sound-alike matching, punctuation,
  voice channel commands, calibration that learns your voice, Classic-styled UI.
