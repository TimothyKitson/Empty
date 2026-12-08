# Claude Buddy

A little 3D desktop pet for Windows.

## Run it

Easiest: download `ClaudeBuddy.exe` from the latest "Build Claude Buddy" run on the Actions tab (Artifacts section) and double-click it. Windows SmartScreen may warn because it's unsigned: click "More info", then "Run anyway".

Or with Python installed: `pip install pystray pillow` (for the tray icon), then double-click `claude_buddy.pyw`.

It adds itself to startup the first time it runs. Turn that off from the right-click or tray menu ("Start with Windows").

## Controls

- Click him: he talks, then chases your mouse. If he catches it, he holds it for 5 seconds.
- Drag him to pick him up, let go to throw.
- Click his bed: 5 minute nap. Click him to wake him up.
- Right-click him, or use the tray icon, for the menu: actions, Power (Sleep, Restart, Shut down) and settings.
- Shut down and restart can be cancelled with the Cancel button at the top or Esc.
- Double-click a sticky note to remove it.
- Hold Esc for a second to make him leave.
