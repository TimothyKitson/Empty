Omarchy Buddy

Claude, the little desktop buddy, for Omarchy (Arch Linux with Hyprland).
There's no .exe on Linux. This folder is the whole app plus an installer.

How to run it on Omarchy

  1. Download OmarchyBuddy.tar.gz (it lands in ~/Downloads).
  2. Open a terminal (Super + Enter) and paste these one at a time:

       cd ~/Downloads
       tar -xzf OmarchyBuddy.tar.gz
       cd OmarchyBuddy
       ./install.sh

  3. Type your password if it asks. It installs a few packages with pacman
     (python, gtk3, gtk-layer-shell, tk, pillow, mpv, libpulse), copies Buddy to
     ~/.local/share/omarchy-buddy and starts him.

That's it. He shows up on your desktop and starts on his own every time you log in.
You can also open him from the app launcher (Super + Space), he's "Omarchy Buddy".

Using him
  He lives on the laptop's built-in screen. If that screen is off or the lid is
  closed he hops to another one, and comes back when it's on again.
  He stays quiet while you're on a call (when an app is using the mic, or a
  Zoom, Meet or Teams call window is open).
  Right-click him for everything: activities, play, race, collection, power and settings.
  Racing: pick Play, Race me. A "Race him!" button shows on the left for 10 seconds.
  Click it to race him with WASD or the arrow keys. Leave it and he races by himself.

If he doesn't show up
  Run ~/.local/bin/omarchy-buddy in a terminal and it will print what is wrong.

Remove
  cd ~/Downloads/OmarchyBuddy
  ./uninstall.sh
