# BLENDER 5.3 REALISM & CAMERA STYLE WORDLIST (Anti-Potato Blueprints)

> **Purpose:** Reference spec for every Blender `bpy` script, MCP prompt, and lookdev pass in `E:\BlenderStudio\` — eliminates raw primitives, pillow-shading, flat roughness, and amateur camera framing. Targets **Branch Education · Animagraffs · Real Engineering · LEMMiNO · Fern** quality.

---

## 1. Geometry & Modeling Modifiers Checklist (Zero Raw Primitives Allowed)

- **Scale & Hygiene:** Real-world metric (`1.0 BU = 1 m`). **Always** run `Ctrl+A → Apply Scale` (`bpy.ops.object.transform_apply(scale=True)`) before beveling, UV unwrapping, or GLB export.
- **Bevel Modifier (mandatory on every hard edge):**
  - Hero macro / machined aluminum: `Width = 0.0005–0.002 m` (`0.5–2 mm`), `Segments = 2–3`, `Profile = 0.5`, `Clamp Overlap = ON`, `Limit Method = Angle (30°)`.
  - Chassis / structural chamfers: `Width = 0.003–0.010 m` (`3–10 mm`), `Segments = 2` (or `1` chamfer at `45°` for military/industrial look).
  - Heavy architectural / concrete: `Width = 0.015–0.030 m`.
- **Weighted Normal Modifier (stack AFTER Bevel):** `Weighting Mode = Face Area`, `Weight = 50`, `Keep Sharp = ON`, `Face Influence = ON` — kills pillow-shading on flat CAD panels.
- **Subdivision Surface (curved housings/shells):** `Viewport = 1`, `Render = 2`, `Boundary Smooth = Keep Corners`, paired with `2 mm` support loops or `Edge Crease = 0.85–1.0`.
- **Panel Lines & Seams:** Boolean cutter grooves `1–3 mm wide × 1–2 mm deep` (or Inset + Extrude `-0.002 m` + `0.4 mm` micro-bevel). Never paint flat lines where rim speculars belong.
- **Micro-Displacement (Cycles hero only):** Adaptive subdivision + Displacement (`Scale = 0.002–0.015 m`, `Midlevel = 0.5`). **For Three.js GLB:** bake to `Normal + AO`, zero raw displacement.
- **Engineering Kitbash Density:** Instance M3–M8 socket-cap hex bolts, countersunk screws, pop rivets, recessed louvers/vents, knurled collars, chamfers, heat-shrink cable boots, and Bézier hydraulic/braided hoses (collection-instanced to fit **6 GB RTX 4050 VRAM**).
- **Edge Wear Mask:** `Ambient Occlusion (Inside=OFF, Distance=0.02–0.08 m)` + `Geometry → Pointiness` clamped via `ColorRamp` × `Noise (Scale=40–120)` → drives slight roughness drop & bright exposed metal along edges.

---

## 2. Principled BSDF Shader & Material Presets (Blender 5.3)

> **Rule:** Never use pure `0.0` black or `1.0` white albedo. Clamp dielectrics to **`0.02–0.85`** linear, bare metals to **`0.50–0.98`**. Break **every** flat Roughness with `SurfaceImperfections001/003` (`±0.05–0.12`).

| Material | Albedo (Hex) | Metallic | Roughness | IOR | Special Settings | GLB / Three.js r188 |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| **Brushed Stainless Steel** | `#B8BDC2` | `1.0` | `0.18–0.32` | — | `Anisotropic: 0.65–0.85`, `Aniso Rot: 0.0/0.25` | `KHR_materials_anisotropy` |
| **Gunmetal / Dark Steel** | `#2B3036` | `1.0` | `0.24–0.42` | — | `acg_Metal046B` + edge wear `#8A9199` (`0.16` rough) | Native PBR |
| **Anodized Aluminum** | `#1E242B` / `#C9CDD2` | `1.0` | `0.28–0.40` | — | Micro-bead Noise (`Scale=800`, bump `0.03`) + `Coat: 0.15` | Native + Clearcoat |
| **Raw / Heat-Blued Titanium** | `#8B857E` | `1.0` | `0.22–0.38` | — | `Thin Film: 220–560 nm`, `Thin Film IOR: 1.75–2.2` | `KHR_materials_iridescence` |
| **2×2 Twill Carbon Fiber** | `#0E0F11` | `0.2–0.4` | `0.25–0.45` | `1.50` | `Coat Weight: 1.0`, `Coat Rough: 0.04–0.08`, `Aniso: 0.45` (bake weave to 2K!) | Clearcoat + baked Normal |
| **Optical / Borosilicate Glass** | `#FFFFFF` | `0.0` | `0.01–0.04` | `1.50–1.52` | `Transmission: 1.0`, Cycles `Dispersion: 0.02–0.04`, single-pane `Thin Wall = ON` | `KHR_materials_transmission` |
| **Polycarbonate / Sapphire** | `#F2F7FF` | `0.0` | `0.02–0.06` | `1.58 / 1.77` | `Thin Wall = ON` for visors & displays | Transmission + Volume |
| **Weathered Concrete / Asphalt** | Poly Haven / ambientCG | `0.0` | `0.72–0.92` *(wet `0.15–0.30`)* | `1.45` | Puddle mask drops roughness + darkens albedo `0.6×` | Native PBR |

---

## 3. Lighting, AgX Color Management & Compositor Stack

- **Color Management (lock BEFORE lighting):**
  - `Display: sRGB` · `View Transform: AgX` *(use `Khronos PBR Neutral` only when QA-matching GLB brand colors)* · `Gamma: 1.0` · `Exposure: -0.5 to +0.5`.
  - **Look:** `AgX - Medium High Contrast` (Branch Education / Animagraffs) · `AgX - Punchy` (hero / anime-science) · `AgX - High Contrast` (LEMMiNO / Fern noir cutaways).
- **Key : Fill : Rim Ratios & Kelvin Contrast:**
  - *LEMMiNO / Fern Noir:* **`8 : 1 : 6`** (`3200 K` tight warm key vs `8000 K` cool rim).
  - *Branch Education / Real Engineering:* **`4 : 1 : 3`** (`5200 K` softbox key, faint cool fill, sharp `6500 K` silhouette rim).
  - *Animagraffs Technical Studio:* **`2 : 1 : 2`** (broad overhead softbox + crisp back rim).
  - **Gobos:** Tight spotlight (`radius = 0.02–0.05 m`) + Voronoi/Wave slat mask for lab/industrial shadow breakup.
  - **Light Linking (5.x):** Bind rim lights strictly to the hero mesh so studio background stays deep dark slate (`#070B12`).
- **Volumetrics (RTX 4050 6 GB Rule):** **Never** put Volume Scatter in World shader. Wrap hero in a bounded cube: `Density: 0.003–0.015`, `Anisotropy: 0.55–0.75`, `Volume Bounces: 0–1`.
- **Blender 5.3 GPU Compositor Effect Stack:**
  1. `Glare (Fog Glow / Bloom)`: `Threshold: 1.2–2.5`, `Size: 7–9`, `Mix: -0.80 to -0.60`.
  2. `Lens Distortion`: `Distort: -0.010`, `Dispersion: 0.003–0.008` (ultra-subtle).
  3. `Vignette`: Blurred ellipse mask (`250–350 px`) multiplied at `0.15–0.30`.
  4. `Film Grain`: `0.02–0.05` subtle organic breakup against YouTube 8-bit banding.
  5. `Mist / Depth Pass`: Normalized to scene bounds for aerial perspective.
- **RTX 4050 6 GB VRAM Cycles Settings:** `Texture Cache: ON`, `OptiX` final denoiser (`DLSS` viewport denoiser on Blender 5.3+), `Adaptive Sampling (Noise: 0.02–0.03)`, `Indirect Clamp: 10.0`, secondary textures capped at `2K`.

---

## 4. Camera Lensing & Motion Presets (36 mm Full-Frame Sensor)

| Shot Purpose | Focal Length | Aperture (`f-stop`) | Use Case |
| :--- | :---: | :---: | :--- |
| **Dramatic Scale / Interior** | `24 mm` | `f/5.6–f/8` | Supersonic corridor, street canyon, hangar establishing |
| **Documentary Hero** | `35 mm` | `f/4.0–f/5.6` | Full destroyer, maglev pod on guideway, action context |
| **Natural Engineering** | `50 mm` | `f/2.8–f/4.0` | Balanced cutaway assemblies, zero wide distortion |
| **Product / Macro Hero** | `85 mm` | `f/2.0–f/2.8` | Railgun muzzle, stator coils, turbine blade, bokeh separation |
| **Telephoto Compression** | `135 mm` | `f/2.8–f/4.0` | Distant ship firing, dramatic stacked viaduct piers |

- **Motion Presets:** `Dolly-In` (Bezier ease 60–150f), `Truck/Parallax` (f/2.8 foreground element), `Crane Reveal` (`add-camera-rigs`), `Turntable` (15–35° hero arc), `Whip-Pan` (8–12f, `Shutter = 0.5–0.7`), `Crash-Zoom` (`35→105 mm` in 6–10f), `Dolly-Zoom` (`dolly-zoom` ext).
- **Handheld Noise (F-Curve Rotation):** Diagram/Animagraffs = **`OFF (0.0)`** · Doc Breathe = `Scale 25–40, Strength 0.003–0.008 rad` · Kinetic Action = `Scale 10–18, Strength 0.012–0.025 rad`.
- **Framing:** Keep Rule of Thirds active with **one clean dark third** reserved for **HyperFrames / Remotion** HUD callouts & kinetic captions.

---

## 5. Three.js `r188` Export Hygiene Gate
1. Apply All Transforms (`Scale = 1,1,1`), recalculate outside normals, check manifold geometry (`print3d-toolbox`).
2. Bake procedural Cycles node graphs (twill carbon, AO edge wear) to flat `2K` PBR maps before export.
3. Export `.glb` with **`+Y Up`**, Meshopt/Draco compression, WebP textures (`≤2048 px`).
4. Cross-check colors under `Khronos PBR Neutral` before matching `AgXToneMapping` inside Three.js `r188`.
