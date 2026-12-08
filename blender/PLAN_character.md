# Plan: Character, Red Jumpsuit (game quality, GTA V level)

## Brief

| | |
|---|---|
| Subject | Adult woman, 18, realistic proportions that clearly read as adult |
| Outfit | Solid red one-piece jumpsuit, fitted close to the body (follows the skin, a few mm off it), long sleeves, full-length legs, front zip, plain shoes |
| Visible skin | Face, ears, neck above the collar, hands |
| Body | Full female body kept under the suit so another session can swap in other clothes |
| Quality | Real-time game character, roughly GTA V level: believable at normal distance, not film close-up |
| Target | Renders + GLB for the web viewer (same setup as the G16 model) |
| Pose | Relaxed standing pose, plus A-pose for the rig |
| Height | 1.65 m |

The full body stays complete under the suit: female shape with breasts, waist, hips, collarbones, shoulder blades, navel, knees, feet with toes and nails. Chest and groin stay smooth with no explicit detail, same as game base bodies. The suit is a separate object, so it can be removed or replaced with other clothes.

## Budget

| Part | Triangles | Textures |
|---|---|---|
| Head, neck, ears | ~7k | 2K albedo / normal / roughness |
| Body (torso, arms, legs, feet) | ~8k | 2K albedo / normal / roughness |
| Hands | ~2k | shares body 2K set |
| Jumpsuit + zip | ~8k | 2K albedo / normal / roughness |
| Shoes | ~1.5k | 1K |
| Eyes, teeth, tongue | ~2k | 512 each |
| Hair cards, brows, lashes | ~5k | 1K alpha atlas |
| Total | ~33k | |

No subdivision, no multires, no hair strands, no cloth sim, no heavy subsurface. Detail lives in baked normal maps.

## Features

- Head: jaw, cheekbones, nose with nostrils, lips, ears with basic folds
- Eyes: eyeball with iris texture, simple glossy cornea shell, no refraction
- Eyelashes and eyebrows as alpha cards
- Teeth and tongue (low poly, mostly hidden)
- Hands with nails, knuckle creases from the normal map
- Body: female proportions, breasts, waist, hips, collarbones, shoulder blades, navel, knees, feet with toes and toenails
- Skin: baked normal for pores and wrinkles at 2K, albedo with slight warm variation, roughness map for shinier T-zone and lips, cheap SSS (small radius) or none
- Hair: shoulder length, hair cards with an alpha atlas, a few layers for volume
- Rig: body skeleton + a few face shape keys (blink, smile, jaw open)

## Steps

### 0. Tooling
- Blender isn't in the container right now. Install it: `pip install bpy` (matching Python version) or the Linux tarball from blender.org.
- Install the MPFB2 add-on (MakeHuman for Blender) and its CC0 assets. Use its game-ready proxy mesh, not the high-res one.
- Everything runs headless from `blender/build_character.py`, like the G16 build.

### 1. Base human
- Generate an MPFB2 human: female, age 18 adult, average build, 1.65 m, low-poly proxy topology.
- Tune face proportions with MPFB targets (eyes, nose, lips, jaw) so she looks like a specific person.
- Add MPFB low-poly eyes, brows, lashes, teeth, tongue.
- Collections: `COL_Body`, `COL_Eyes`, `COL_Hair`, `COL_Suit`, `COL_Rig`, `COL_Lights`, `CAM_*`.

### 2. Textures
- Skin albedo and roughness from MPFB skin, warmed up a bit on cheeks, nose, ears, knuckles.
- Pore and wrinkle detail as a procedural normal, baked once to a 2K map.

### 3. Jumpsuit
- Take the body faces from neck to wrists and ankles, push them out ~3 mm, no solidify (single-sided with backface culling off).
- Clean edge loops at the collar, cuffs and ankles; simple collar, cuff bands, low-poly zip with a pull tab.
- Wrinkles and seam stitches baked into the suit normal map (quick sculpt on a temp high-res copy, bake, delete the copy).
- Material: solid red (around #B0141C), roughness ~0.6, fine weave in the normal.
- Keep the body whole. Hide poke-through with a Mask modifier on a `hidden_under_suit` vertex group, toggled off when the suit is swapped.
- Suit is its own object `SM_Jumpsuit` so the other session can delete or replace it.
- Shoes: plain black sneakers, low poly.

### 4. Hair
- 4 to 6 layers of hair cards shaped around the head, shoulder length, natural brown.
- Alpha-hashed material so it works in real time.

### 5. Rig and pose
- MPFB game rig, weights checked at shoulders, elbows, hips, knees.
- Suit copies body weights with Data Transfer, then Armature modifier.
- Face shape keys: blink, smile, jaw open.
- Pose: relaxed standing, slight weight shift.

### 6. Render (cheap)
- Simple 3-light setup + gray backdrop.
- Eevee if it runs headless here, otherwise Cycles at 64 samples + denoise, 1080p.
- Renders to `renders/`: full body front, 3/4, side, face close-up.

### 7. Check and ship
- One render-review-fix pass for anything that looks off (suit poke-through, hair gaps, plastic skin).
- Check triangle count stays near 33k, body looks right with the suit hidden, names follow `SM_ / MAT_ / ARM_ / CAM_ / LGT_`.
- Export GLB to `site/` and add a viewer page.
- Commit the `.blend`, build script, renders and GLB.

## Files

- `blender/build_character.py`
- `blender/character.blend`
- `renders/character-*.png`
- `site/character.glb`, `viewer/character.html`
