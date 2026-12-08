# Plan: Realistic Character, Red Jumpsuit

## Brief

| | |
|---|---|
| Subject | Adult woman, 18, realistic proportions that clearly read as adult |
| Outfit | Solid red one-piece jumpsuit, fitted close to the body (follows the skin, a few mm off it), long sleeves, full-length legs, front zip, plain shoes |
| Visible skin | Face, ears, neck above the collar, hands |
| Style | Photoreal, Cycles |
| Target | Portfolio renders + GLB for the web viewer (same setup as the G16 model) |
| Pose | Relaxed standing pose, plus A-pose for the rig |
| Budget | Base mesh ~15k quads, Subdivision 2 at render; hair ~60k strands; 4K textures |
| Height | 1.65 m |

The body under the suit is a plain base mesh with no explicit anatomy, and every part of it hidden by the suit gets masked out (stops poke-through and keeps the file light, standard practice for clothed characters).

## What "every feature" covers

- Head: skull shape, jaw, cheekbones, nose with nostrils, lips, philtrum, chin, ears with full cartilage folds
- Eyes: separate eyeball, iris with depth, refractive cornea, pupil, sclera veins, tear line and wet edge, caruncle
- Eyelids, eyelashes (curve strands), eyebrows (curve strands)
- Mouth interior: teeth, gums, tongue
- Hands: knuckles, creases, fingernails, cuticles
- Skin: subsurface scattering, pores, fine wrinkles, slight color variation (redness on nose/cheeks/knuckles), peach fuzz on the face, roughness map for oily T-zone
- Hair: shoulder length, curve-based groom with clumping, frizz and flyaways
- Rig: full body + face shape keys for basic expressions

## Steps

### 0. Tooling
- Blender isn't in the container right now. Install it: `pip install bpy` (matching Python version) or the Linux tarball from blender.org.
- Install the MPFB2 add-on (MakeHuman for Blender) and its CC0 asset packs. That gives a realistic, properly topologized human base with eyes, teeth, tongue, brows, lashes and a rig, which beats building a face from primitives.
- Everything runs headless from `blender/build_character.py`, like the G16 build.

### 1. Base human
- Generate an MPFB2 human: female, age slider set to 18 adult, average build, 1.65 m.
- Tune face proportions with the MPFB targets (eye spacing, nose, lips, jaw) so she looks like a specific person instead of the default.
- Add the MPFB eyes, eyebrows, eyelashes, teeth and tongue proxies.
- Collections: `COL_Body`, `COL_Eyes`, `COL_Hair`, `COL_Suit`, `COL_Rig`, `COL_Lights`, `CAM_*`.

### 2. Face and hand detail
- Multires on the head and hands for sculpted detail: lip lines, nasolabial area, under-eye, knuckle wrinkles, nail beds.
- Bake a normal map from the multires down to the base level.
- Procedural pore and micro-wrinkle normal layered on top (noise + voronoi in the shader, masked to the face and hands).

### 3. Skin shader
- Principled BSDF, Random Walk SSS, subsurface radius tuned for skin (red scatters farthest).
- Albedo: base tone + painted variation masks (cheeks, nose, ears, knuckles warmer).
- Roughness map: shinier T-zone and lips, matte cheeks.
- Separate materials for lips, nails, teeth, gums, tongue, eye parts.

### 4. Eyes
- Eyeball with iris texture and concave iris geometry, refractive cornea shell (IOR 1.376), clear-coat wet layer.
- Tear line mesh along the lower lid, slight AO shadow mesh at the lid edges.

### 5. Hair
- Hair curves (Geometry Nodes groom): guides, interpolate, clump, curl, frizz, a few flyaways.
- Brows and lashes as short curves following the MPFB placement.
- Principled Hair BSDF (Chiang), natural brown, melanin ~0.6.
- Peach fuzz: very short sparse curves on the cheeks and jaw.

### 6. Jumpsuit
- Duplicate the body faces from neck to wrists and ankles, push them out ~3 mm along normals, add Solidify for 1.5 mm fabric thickness.
- Clean the edge loops at the collar, cuffs and ankles; add a folded collar, cuff bands and a front zipper with a pull tab.
- Seam lines: shoulders, side seams, inseam, waist; small stitch normal along each seam.
- Wrinkles: short cloth sim pinned at shoulders and waist, settled, applied; light sculpt pass for creases at elbows, knees and hips.
- Material: solid red (around #B0141C), fabric sheen, fine weave normal, roughness ~0.6.
- Mask modifier on the body using a `hidden_under_suit` vertex group so only the face, neck, hands stay.
- Shoes: plain black sneakers, simple mesh.

### 7. Rig and pose
- MPFB rig (or Rigify), weights checked at shoulders, elbows, hips, knees.
- Suit gets a Data Transfer of the body weights + Armature modifier so it moves with her.
- Face shape keys: blink, smile, brow raise, jaw open.
- Pose: relaxed standing, slight weight shift, arms down.

### 8. Lighting and render
- Studio setup: soft key at 45 degrees, fill, rim light for the hair, neutral gray backdrop, HDRI for reflections.
- Camera: 85 mm portrait for the face close-up, 50 mm full body.
- Cycles, 512 samples + denoise, AgX view transform, filmic contrast.
- Renders to `renders/`: full body front, 3/4, side, back, face close-up, hand close-up.

### 9. Check and ship
- Screenshot loop: render, list what looks fake (plastic skin, dead eyes, helmet hair, suit too smooth), fix, repeat up to 3 times.
- Check: no suit poke-through in any render, no stray hidden geometry, names follow `SM_ / MAT_ / ARM_ / CAM_ / LGT_`.
- Export GLB (decimated hair cards for web, since curves don't export) to `site/` and add a page to the viewer.
- Commit the `.blend`, build script, renders and GLB.

## Files

- `blender/build_character.py`
- `blender/character.blend`
- `renders/character-*.png`
- `site/character.glb`, `viewer/character.html`
