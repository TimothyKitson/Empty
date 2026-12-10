# Buddy & Claude Buddy

Desktop pets for Windows, plus a Linux build for Omarchy.

- **Buddy** (`claude_buddy.pyw`, `Buddy.exe`): the original, Claude only.
- **Claude Buddy** (`claude_buddy_dad.pyw`, `ClaudeBuddy.exe`): a calm Claude made to stay out of the way while you work.
- **Omarchy Buddy** (`omarchy_buddy.py`, `OmarchyBuddy.tar.gz`): Claude Buddy for Omarchy (Arch Linux with Hyprland).

## Run it

Download `Buddy.exe` or `ClaudeBuddy.exe` from the latest "Build Claude Buddy" run on the Actions tab (Artifacts section) and double-click it. If SmartScreen warns, click "More info", then "Run anyway".

With Python: `pip install pystray pillow`, then double-click the `.pyw` file. Both need `buddy_extras.py` next to them, and Claude Buddy also needs `dadsys.py`.

**Voice.** Both use the ElevenLabs voice "Christian - Warm American Commercial". Every line is pre-generated into the `voice` folder and bundled into the exe, so it works offline with no API key. New lines need a regen: `python gen_voices.py --engine elevenlabs` with an ElevenLabs key (ELEVENLABS_API_KEY). Lines missing from the folder show as a silent bubble.

**Controls page.** Right-click him and pick "Controls" to see every click, drag and key he reacts to.

Both add themselves to startup the first time. Turn that off with "Start with Windows" in the right-click or tray menu.

## Omarchy Buddy

Download `OmarchyBuddy.tar.gz` from the "Build Claude Buddy" run (Artifacts, OmarchyBuddy), then:

```
tar xzf OmarchyBuddy.tar.gz
cd OmarchyBuddy
./install.sh
```

The installer adds anything missing with pacman (python-gobject, python-cairo, gtk3, gtk-layer-shell, tk, python-pillow, mpv), copies him to `~/.local/share/omarchy-buddy`, adds "Omarchy Buddy" to the app launcher and starts him. `./uninstall.sh` removes him.

On Wayland a Tk window can't be see-through, so `buddy_wl.py` draws him on a transparent gtk-layer-shell overlay instead. It's a stand-in for the Tk canvas the Windows builds draw on, so the same Claude Buddy code runs on both. Clicks only land on Buddy and his things; everywhere else goes through to your windows. He stays on the laptop's built-in screen (eDP) when there is one, moves to another screen if it's turned off or unplugged, and comes back when it returns. Set `BUDDY_MONITOR` to a Hyprland monitor name to pick a different one. He stays quiet during calls: PipeWire tells him when another app is recording from the mic, and Hyprland's window titles show Zoom, Meet or Teams calls. With "Stay quiet during calls" on he also listens for people talking, through `parec`. The right-click menu is a native GTK menu, and the Controls and Collection windows open as floating Hyprland windows. During a race the overlay takes the keyboard, and Esc gives it back.

He speaks through mpv (or pw-play / paplay), shuts down, restarts and sleeps the computer with systemctl, and follows your mouse through Hyprland's socket. Settings live in `~/.config/omarchy-buddy`. "Start when I log in" writes an autostart entry and an `exec-once` line in `~/.config/hypr/autostart.conf`. The Windows-only extras (fixing your sound, staying quiet on calls, the idle mouse wiggle and the tray icon) are left out.

## Art and the cBuddy folder

Both apps make real things. Painting is a full landscape, painted stroke by stroke on the easel: sky, clouds, snowy mountains, a lake with reflections, happy little trees. When he's done he holds it up so you can see it. Clay builds a little low-poly sculpture piece by piece on a turntable (snowman, cat, duck, penguin, cactus, mushroom, turtle, vase, or a mini him). Origami folds a sheet into a crane, boat, fox, star, heart, butterfly or plane.

Everything he makes goes into **Documents\cBuddy**:

- `Paintings` has each painting as a PNG.
- `Clay` and `Origami` have each model as an `.obj` (opens in any 3D app) plus an `.html` file that opens in any browser so you can spin it around. No Blender needed.
- `Buddy.md` / `Claude Buddy.md` lists everything that's changed from a fresh install (outfit, size, settings) and everything he's made. If you delete him and reinstall, he reads this file and comes back with the same settings. His art is still sitting in the folder.

Right-click him and pick **Collection** to browse it all in a gallery. Click a painting to see it big, or a model to spin it.

## Claude Buddy

He lives on the laptop's built-in screen (the one you use least when a monitor is plugged in), above the taskbar. He's hidden from screen sharing and screenshots.

**He barely talks.**
- No random chatter. His own lines (greetings, couch comments): at most once every 2 hours.
- Feature lines (nap, "still working?", sound fix, idle nudge): at most once every 30 minutes.
- Anything else he says out loud at most once every 3 minutes; the rest is a silent bubble.
- Never during a call, and not for 10 minutes after one.
- He never chases your mouse for fun.

**Where he lives.** He stays on the built-in laptop display. He only crosses over to another monitor for a reason: to grab the mouse, to open Quick Settings for the sound fix, or when you ask him to "Come here" while your cursor is over there. Then he walks back home.

**Keeping the PC awake.** If you haven't touched anything for 4 minutes, he walks to your cursor (crossing to the other monitor if that's where it is), grabs it and wiggles it a little, then puts it back where it was. He does it again every 4 minutes while you're away, so the PC doesn't sleep and Teams doesn't show you as away. He doesn't do it while the screen is locked, and lets go right away if you move the mouse. His wiggles don't count as you coming back, so naps, nudges and "welcome back" still work off your real activity.

**Calls and talking.** He stays quiet when:
- the mic is in use by another app, or a Zoom, Meet, Teams, Webex or Slack huddle window is open;
- he hears someone talking (mic level check only, nothing is recorded). While he's speaking himself, the threshold goes up so his own voice doesn't count.

If he's mid-sentence when a call starts, he stops and a small "Shh" tag shows above his head. Turn mic listening off with "Stay quiet during calls (uses mic)".

**While you work.** Every 45 to 90 minutes of work, or when you come back after a break, he either:
- says he's bored, drags the bed in and naps for 10 minutes. When he wakes up, if you typed or clicked within 5 seconds of that, he asks "You're still working?". Then he pushes the bed away and makes breakfast.
- drags the couch out and watches for a few minutes, then puts it away.

**Breakfast.** He wheels in a stove with a pan and spatula, cracks two eggs, lays bacon, cooks and flips it, plates it, turns the burner off and puts the stove away. Then he sits down to eat, brings a wash tub, scrubs the plate and carries everything off.

**If you're idle for 1 minute**, he says "Stop slacking, let me help you." (at most every 30 minutes).

**Sound fix.** If your sound is muted, at zero, or on AirPods, he walks to the corner, opens Quick Settings, picks your speakers and drags the volume to 30%. If you switch back to AirPods or mute it again, he leaves it alone for a full day. He never does this during a call, and stops if you touch the mouse.

**Other things he does quietly:** juggles (sometimes drops one), reads a book, gets a morning coffee, a little Friday dance, and leaves encouraging notes (at most 3 on screen). Now and then he stretches, scratches his head, taps his foot, waters his plant, does a little yoga or meditates. On school days he reminds you the kids get home at 3:30.

**Play menu.** Ball, race, guitar, painting, clay, origami, kite, fishing, plant, bubbles, paper airplane, block tower, jump rope, hula hoop, skateboard, yoga, meditate. Click the ball while he's playing to kick it yourself.

**Race me.** He drags a rolled-up racetrack out onto your desktop, unrolls it, grabs a controller and races you. Every track is random. WASD or the arrow keys drive, Space is the handbrake (tap it to start a drift, and turning too hard at speed drifts too). Races are 3 laps. Press T for endless laps, then T again to finish after one more lap. R gives a new track, Esc makes him roll it back up. If the keys don't respond, click the track first. In Claude Buddy and Omarchy Buddy a "Race him!" button shows on the left for 10 seconds once the track's out. Click it to race him, or leave it and he races 3 laps by himself and packs up.

**Controls**
- Customize: hover over an outfit item to try it on, click to keep it.
- Right-click him: Controls, Do something (nap, breakfast, watch with me, juggle, read, coffee, dance, fix my sound, and more), Play, Collection, Customize (size and outfit), Power.
- Right-click a note to poof it. He'll be a little sad.
- Drag and throw him around.
- Hold Esc for 1 second to make him leave.

## Buddy

- Click to poke, drag and throw.
- Customize: hover over an outfit item to try it on, click to keep it.
- Right-click menu with a Controls page, actions, a Play menu, power controls, size and outfits.
- Play menu: ball (click the ball to kick it too), race, guitar, painting, clay, origami, kite, fishing, plant, bubbles, paper airplane, block tower, jump rope, hula hoop, skateboard, yoga, meditate. He also does these on his own, plus little fidgets.
- Only messes with your mouse about once every 15 minutes at most, and never when you just poke or wake him. Turn it off with "Mess with my mouse".
- Closes YouTube Shorts after 5 minutes of scrolling.
- Pranks: now and then he warps your screen for a few seconds (stretch, squish, flip, mirror, tilt, zoom, pixelate, invert, ripple, old TV, shake, black bars, holes, flashlight). Click anywhere or press Esc to put it back.
- Watches YouTube with you from the couch.
- Fetches sticky notes. Right-click or double-click a note to remove it.
- Shut down and restart animations can be cancelled with the Cancel button or Esc.
