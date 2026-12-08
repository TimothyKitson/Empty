# Buddy & Claude Buddy

Two desktop pet applications for Windows. Both feature 3D avatars with customizable sizes and clothing.

- **Buddy**: Girl avatar with full features (YouTube/game detection, toy box, couch watching, sticky notes).
- **Claude Buddy - Dad Edition**: Claude avatar that mostly watches from the couch. Only interrupts when you're idle (no mouse/keyboard for 60 seconds) with helpful reminders to get back to work.

## Run it

Easiest: download the latest `.exe` files from the "Build Claude Buddy" run on the Actions tab (Artifacts section) and double-click. Windows SmartScreen may warn: click "More info", then "Run anyway".

Or with Python installed: `pip install pystray pillow` (for the tray icon), then double-click either `claude_buddy.pyw` (Buddy) or `claude_buddy_dad.pyw` (Dad edition).

It adds itself to startup the first time it runs. Turn that off from the right-click or tray menu ("Start with Windows").

## Controls

- **Click**: talk and chase your mouse. If caught, holds it for 5 seconds.
- **Drag & throw**: pick them up and toss them around the screen.
- **Bed**: click to nap for 5 minutes. Click again to wake them up.
- **Couch**: auto-appears when you watch YouTube or play games. They sit and watch with you.
- **Toys**: grab one from the menu to play. They chase and kick bouncy balls around.
- **Right-click**: menu with actions (dance, drink, wave, fetch), power controls, customization, and settings.
  - Customize: pick sizes (small/medium/large) and outfit pieces (hats, clothing, glasses, shoes).
  - Grab a toy, bring a note, or chase your mouse from the "Do something" menu.
- **Shut down/restart**: can be cancelled with the Cancel button at the top or Esc.
- **Sticky notes**: right-click or double-click to remove.
- **Drag nodes**: right-click to show nodes on each body part, drag to pose them with spring physics.
- **Prank mode** (Claude avatar only): 5% chance per minute to mess with your screen for 5 seconds. Click the pet or press Esc to fix it.
- **Claude detection** (Claude avatar only): when Claude app or claude.ai is open, the pet reacts.
- **Hold Esc**: 1 second to make them leave.

## Features

- Multiple outfit options and sizes
- Automatic YouTube and game detection (pulls out couch to watch)
- Toy box with physics-based bouncy balls
- Sticky notes that the pet can fetch
- Prank mode and Claude app detection (Claude avatar)
- Runs at startup (optional)
- Detects restarts and says "I missed you!"
- Right-click customization menu with outfit options
