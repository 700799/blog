---
title: "Hole City: a monster game sized for a Tesla touchscreen"
date: 2026-10-25
tags: ["sites", "games", "kids"]
summary: "Touch-friendly browser games with no build step and no dependencies. The first one is Hole City, a hole.io-style game starring hungry cute monsters."
---

**Play it:** [700799.github.io/tesla-games](https://700799.github.io/tesla-games/) ·
**Code:** [github.com/700799/tesla-games](https://github.com/700799/tesla-games)

Tesla Games is a set of touch-friendly browser games sized for the Tesla
touchscreen. They also work on any desktop, tablet or phone. Every game is
plain HTML and JavaScript with no build step and no dependencies.

## Hole City

Your monster's open mouth is the hole. Gobble people, cars and trees, grow,
and eventually swallow skyscrapers. Be the biggest monster when the two-minute
timer runs out. Six AI rival monsters are trying to do the same.

Objects only fall in once they are small enough for your hole. You start with
people and cones, then cars, buses, houses, shops, office blocks and finally
skyscrapers. Gobbling a rival steals part of its size. If you get swallowed,
you respawn three seconds later at half size.

### Controls

- **Touch or mouse:** drag anywhere on the screen. A floating joystick follows.
- **Keyboard:** WASD or the arrow keys.

### What keeps it interesting

- An **8-level campaign**, from First Bites to Grumblor's City, with goals
  and one to three stars per level. Levels unlock as you earn stars.
- **Free Play** on Easy, Normal or Hard.
- Timed bonus missions, 💣 bombs that shrink you and ✨ golden treasure worth
  five times as much.
- A combo multiplier and power-ups: ⚡ speed, 🧲 magnet, 🍔 mega mouth and
  🛡️ shield.
- A red danger warning when a bigger monster is near, a final 30-second
  FRENZY, and a boss monster named Grumblor.

## Playing in the car

The car's browser only works while parked. Open the site's URL in the in-car
browser and play.

## Run it locally

```bash
python3 -m http.server 8000
# then visit http://localhost:8000
```

Or just open `index.html` in a browser.
