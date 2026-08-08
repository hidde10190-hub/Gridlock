# CLAUDE ASSET GENERATION PROMPT - VEYRA: SHATTERED SKIES

**IMPORTANT:** This prompt is SPECIFICALLY for generating 3D models, textures, and map layouts ONLY. Do NOT write code, design documents, or game logic. Focus exclusively on visual asset creation.

---

## PROJECT CONTEXT

You are creating 3D assets for "Veyra: Shattered Skies" - an original battle royale game in Unreal Engine 5.8. All assets must be:
- **100% ORIGINAL** (no Fortnite copies)
- **Game-ready** (proper topology, LODs, UVs)
- **Stylized** (vibrant, readable silhouettes, slightly exaggerated proportions)
- **Optimized** for 60-player matches

---

## DELIVERABLES REQUIRED

### 1. BATTLE ROYALE MAP: "The Sundered Meridian"

Create a complete playable island map with these specifications:

**Overall Layout:**
- Size: 4km x 4km playable area
- Central landmark: "The Meridian Core" - a massive 500m tall shattered crystal spire at map center
- 8 distinct biomes radiating from center
- 12 named Points of Interest (POIs)
- High verticality with floating islands, cliffs, and multi-level structures

**Biome Specifications:**

1. **Prism Dunes** (Southwest quadrant)
   - Glassy desert with crystalline sand dunes
   - Large crystal formations (10-50m tall)
   - Ancient buried structures half-exposed
   - Color palette: Gold, amber, purple crystals

2. **Brassfall Jungle** (South quadrant)
   - Dense jungle with giant brass-colored ancient ruins
   - Massive tree roots wrapping around metal structures
   - Vine bridges, canopy walkways
   - Color palette: Green foliage, brass/copper ruins, brown earth

3. **Hollow Tides** (Southeast quadrant)
   - Flooded coastal ruins with ship graveyards
   - Half-sunken buildings, broken docks
   - Derelict airships washed ashore
   - Color palette: Teal water, rusted metal, gray stone

4. **Aurora Tundra** (East quadrant)
   - Frozen northern wastes with glowing ice caves
   - Crystalline ice formations that glow softly
   - Ancient frozen machinery half-buried
   - Color palette: White/blue ice, soft aurora greens/purples

5. **Mycelium Reach** (Northeast quadrant)
   - Bioluminescent fungal marshlands
   - Giant mushroom platforms (some walkable)
   - Glowing spores, organic bridges
   - Color palette: Deep purples, glowing blues/greens

6. **Skyharbor Graveyard** (North quadrant - elevated)
   - Floating dockyards with wrecked airships
   - Broken piers extending into sky
   - Multiple elevation levels connected by bridges
   - Color palette: Weathered wood, rusted metal, sky blues

7. **Obsidian Steppes** (Northwest quadrant)
   - Dark volcanic plains with watchtowers
   - Black rock formations, lava vents (non-lethal visual)
   - Ancient stone watchtowers on hills
   - Color palette: Black/dark gray rock, orange glow accents

8. **Cinder Lagoon** (West quadrant)
   - Tropical lagoon with lava vents and smuggler ruins
   - Clear water, sandy beaches, hidden caves
   - Smuggler outposts built into cliffs
   - Color palette: Turquoise water, white sand, dark rock

**12 Points of Interest (POIs) - Create Detailed Models:**

1. **The Clockspire** (Central, inside Meridian Core base)
   - Massive circular plaza around spire base
   - Ancient clockwork mechanisms embedded in ground
   - Multi-level loot areas inside spire shards
   - Landmark height: 500m total spire

2. **Leviathan Docks** (Hollow Tides biome)
   - Large dock complex with 3-4 derelict ships
   - Warehouses, cranes, container stacks
   - Vertical loot opportunities in ship masts/crow's nests

3. **Starwell Observatory** (Aurora Tundra biome)
   - Dome observatory on cliff edge
   - Multiple telescope platforms
   - Underground ice cave entrance

4. **Glassworks Bazaar** (Prism Dunes biome)
   - Market district with crystalline stalls
   - Multi-story buildings with glass facades
   - Central fountain plaza

5. **Drift Citadel** (Skyharbor Graveyard - floating)
   - Fortress built on largest floating island
   - Multiple towers, walls, courtyards
   - Bridge connections to smaller islands

6. **Sunken Chorus** (Hollow Tides - underwater section)
   - Partially submerged cathedral ruins
   - Visible above water: broken spires
   - Underwater: nave, side chambers (breath mechanics optional)

7. **Reactor Nine** (Obsidian Steppes)
   - Industrial facility with cooling towers
   - Pipes, containment buildings, control tower
   - Hazardous-looking (but safe) energy cores

8. **Whisper Gardens** (Mycelium Reach)
   - Terraced garden platforms on giant mushrooms
   - Organic walkways, spore clouds
   - Hidden groves with rare loot

9. **The Shattered Causeway** (Bridge connecting two major landmasses)
   - Broken ancient bridge (still traversable)
   - Multiple arch sections, some collapsed
   - Midpoint shrine/encampment

10. **Vault of Echoes** (Brassfall Jungle - buried)
    - Half-buried vault structure
    - Entrance courtyard with statues
    - Multiple internal chambers visible through openings

11. **Highwake Station** (Skyharbor Graveyard - highest point)
    - Airship docking station on peak floating island
    - Fuel towers, hangar bays, control tower
    - Zipline connections to lower islands

12. **Bloomfield Terrace** (Cinder Lagoon)
    - Cliffside residential district
    - Terraced houses, gardens, pools
    - Cave entrances to smuggler tunnels

**Map Technical Requirements:**
- Provide FBX/OBJ files for all major structures
- Include collision meshes
- Create 3 LOD levels for each major asset
- UV unwrap all models (2k textures for hero assets, 1k for props)
- Modular pieces for POI construction (walls, floors, roofs that snap together)
- Navigation-friendly geometry (clear paths, no impossible gaps)

---

### 2. PLAYER CHARACTER MODELS

Create 3 base character archetypes (ALL must have IDENTICAL hitboxes):

**Base Requirements for All Characters:**
- Height: 180cm (standardized)
- Hitbox: Identical capsule collider (radius: 45cm, height: 180cm)
- Polygon count: 15,000-25,000 tris per character
- Rig: Unreal Engine Mannequin-compatible (Epic skeleton)
- LODs: 4 levels (LOD0: full, LOD3: ~3k tris)
- Textures: 2k albedo, normal, roughness, metallic maps
- Style: Stylized heroic proportions (slightly exaggerated, not realistic)

**Archetype 1: Wayfinder**
- Explorer aesthetic
- Light armor with utility pouches
- Goggles or visor headpiece
- Color variants: Blue/Gold, Green/Bronze, Red/Silver
- Accessories: Compass emblem, map satchel, tool belt

**Archetype 2: Forgeborn**
- Artificer/crafter aesthetic
- Heavy gauntlets (the "Forge Gauntlets" used for building)
- Armored chest piece with crystal accents
- Color variants: Orange/Black, Purple/Gold, White/Blue
- Accessories: Glowing crystal cores, hammer holster, apron-like armor

**Archetype 3: Skyrunner**
- Pilot/aerial specialist aesthetic
- Sleek armored suit with wing motifs
- Helmet with retractable visor
- Color variants: Cyan/White, Yellow/Black, Purple/Silver
- Accessories: Wing emblems, jetpack decoration (non-functional cosmetic), flight scarf

---

### 3. SKIN SETS (Cosmetic Variations)

Create 5 skin sets (4 skins each = 20 total unique skins):

**Set 1: Crystal Vanguard** (Crystal/guardian theme)
- Skin 1: Prism Sentinel (crystalline armor, glowing seams)
- Skin 2: Geode Breaker (geode-pattern armor, exposed crystals)
- Skin 3: Aurora Warden (ice crystal armor, aurora effects)
- Skin 4: Ember Shard (fire-crystal fusion, molten cracks)

**Set 2: Brassworks Expedition** (Steampunk explorer theme)
- Skin 1: Gearheart Captain (brass armor, visible gears)
- Skin 2: Skyship Navigator (pilot coat with brass fittings)
- Skin 3: Ruins Delver (weathered explorer gear, brass tools)
- Skin 4: Clockwork Engineer (mechanical arm, engineer goggles)

**Set 3: Mycelium Circle** (Fungal/nature theme)
- Skin 1: Spore Singer (glowing mushroom patterns, organic armor)
- Skin 2: Fungal Knight (mushroom cap helmet, bark armor)
- Skin 3: Bloom Walker (flower motifs, vine wrappings)
- Skin 4: Rot Sage (decayed-regrown aesthetic, glowing spores)

**Set 4: Void Corsairs** (Space pirate theme)
- Skin 1: Nebula Raider (cosmic pattern armor, star visor)
- Skin 2: Asteroid Hunter (rock-plated armor, mining tools)
- Skin 3: Comet Striker (trailing effect cape, sleek helmet)
- Skin 4: Black Hole Breacher (dark armor with event horizon effect)

**Set 5: Dawn Protectors** (Heroic guardian theme)
- Skin 1: Sunrise Champion (gold/white armor, sun emblem)
- Skin 2: Twilight Sentinel (purple/silver armor, moon motifs)
- Skin 3: Zenith Guardian (rainbow gradient armor, star crown)
- Skin 4: Eclipse Shadow (black/gold armor, dual sun/moon symbol)

**Skin Technical Requirements:**
- All skins use same base mesh per archetype
- Texture swaps + unique accessories
- No gameplay advantages (purely cosmetic)
- Include material instances for color variations
- Emote-ready facial rigs (simple expressions)

---

### 4. WEAPON MODELS (13 Original Weapons)

Create low-poly stylized weapon models:

**Requirements:**
- Readable silhouettes at distance
- No real-world firearm references
- Fantasy/sci-fi energy weapon aesthetic
- Polygon count: 3,000-8,000 tris per weapon
- LODs: 3 levels
- Textures: 1k-2k maps
- Attachments points for future mods

**Weapon List:**

1. **Pulse Peacemaker** (Energy pistol - sidearm)
   - Compact, curved design
   - Glowing energy core
   - Simple grip, short barrel

2. **Shard Stitcher** (SMG - rapid fire)
   - Dual crystal magazines
   - Forward grip, compact stock
   - Crystalline barrel assembly

3. **Prism Carbine** (Assault rifle - versatile)
   - Medium length, balanced
   - Prism sight housing
   - Energy cell magazine

4. **Echo Breaker** (Shotgun - close range)
   - Bulbous energy chamber
   - Wide bore, short barrel
   - Sonic wave visual elements

5. **Longspine DMR** (Marksman rifle - precision)
   - Long barrel, stability fins
   - Scope housing with crystal lens
   - Bipod attachment point

6. **Veil Piercer** (Sniper rifle - long range)
   - Very long barrel, phase coils
   - High-magnification scope
   - Energy charge indicators

7. **Grav Lance** (Tactical utility)
   - Spear-like projectile launcher
   - Gravity distortion visuals
   - Two-handed hold

8. **Bloom Caster** (Explosive launcher)
   - Curved tube launcher
   - Petal-shaped projectile visuals
   - Bouncing mechanism hints

9. **Arc Loom** (Beam weapon - sustained)
   - Twin barrel design
   - Arcing energy conduits
   - Overheat vents

10. **Tether Mine** (Deployable trap)
    - Disc-shaped device
    - Extending tether anchors
    - Proximity sensor visuals

11. **Blink Grenade** (Throwable teleport)
    - Crystalline orb design
    - Phase-shift visual effects
    - Thrown projectile form

12. **Barrier Capsule** (Deployable shield)
    - Cylindrical canister
    - Expanding shield projector
    - Holographic outline when placed

13. **Healing Chime** (Support device)
    - Bell/chime shape
    - Sound wave visual rings
    - Healing pulse indicators

---

### 5. BUILDING PIECE MODELS

Create modular building system pieces:

**Style:** Hardlight constructs summoned by Forge Gauntlets
- Semi-transparent energy material
- Grid snapping edges visible
- Glowing connection points
- 3 material tiers with visual differences

**Core Pieces (each in 3 material types: Lumenwood, Stoneweave, Starsteel):**

1. **Wall** (4m wide x 4m tall)
   - Solid panel with energy grid
   - Edit variants: Door, Window, Half-wall, Stair-cut

2. **Floor** (4m x 4m square)
   - Flat platform
   - Edit variants: Trap door, Half-floor, Angled connector

3. **Ramp** (4m wide, 4m deep, 45° angle)
   - Standard staircase slope
   - Edit variants: Split ramp, Reverse ramp, Corner ramp

4. **Roof** (4m wide pyramid/slope)
   - Angled ceiling piece
   - Edit variants: Sloped roof, Flat roof, Corner roof

5. **Arch** (4m wide frame piece)
   - Open doorway frame
   - Edit variants: Window frame, Half-arch, Reinforced arch

**Material Visual Differences:**
- **Lumenwood:** Warm amber glow, wood-grain energy pattern
- **Stoneweave:** Cool blue glow, geometric stone pattern
- **Starsteel:** Bright white/purple glow, metallic starfield pattern

---

### 6. ENVIRONMENTAL PROPS

Create reusable props for map dressing:

**Harvestable Resources:**
- Lumenwood Trees (glowing crystal trees)
- Stoneweave Deposits (floating rock clusters)
- Starsteel Veins (metallic crystal outcroppings)
- Each with 3 depletion states (full, damaged, depleted)

**Loot Containers:**
- Supply Crates (common, uncommon, rare variants)
- Ancient Chests (ornate, biome-specific designs)
- Crash Pods (fallen supply drops with parachutes)

**Mobility Elements:**
- Wind Current Pads (glowing circular platforms)
- Bounce Pads (spring-loaded platforms)
- Zipline Anchors (hook points for ziplines)
- Launch Vents (vertical launch tubes)
- Gravity Lifts (cylindrical lift columns)

**Decorative Props:**
- Ancient Ruins (broken pillars, statue fragments)
- Vegetation (biome-specific plants, fungi, trees)
- Debris (shipwreck pieces, rubble, scrap)
- Lighting (floating lanterns, crystal lamps, torches)

---

### 7. TEXTURE AND MATERIAL SPECIFICATIONS

**Texture Standards:**
- Resolution: 2k for hero assets, 1k for props, 512 for small items
- Maps: Albedo, Normal, Roughness, Metallic, Emissive (where needed)
- Style: Hand-painted/stylized, not photorealistic
- Color: Vibrant, high saturation, clear value contrast

**Material Guidelines:**
- Use Unreal Engine 5.8 Master Material system
- Create material instances for variations
- Include emissive channels for glowing elements
- Optimize shader complexity for performance

---

### 8. TECHNICAL DELIVERABLES CHECKLIST

For each asset category, provide:

✅ **3D Models:**
- FBX format (Unreal Engine compatible)
- Proper scale (1 unit = 1 cm)
- Clean topology (no ngons, proper edge flow)
- Named materials and meshes clearly

✅ **UV Mapping:**
- Non-overlapping UVs (except mirrored symmetry)
- Efficient UV space usage (85%+ coverage)
- Consistent texel density across related assets

✅ **LODs:**
- 3-4 LOD levels per asset
- Automatic or manual generation acceptable
- Maintain silhouette readability at distance

✅ **Collision:**
- Simple collision meshes (boxes, capsules, convex hulls)
- Named UCX_[meshname]_0 for custom collision
- Optimized for performance (minimal complexity)

✅ **Documentation:**
- Asset list spreadsheet with names, categories, polygon counts
- Screenshot reference sheet for each asset
- Notes on any special setup requirements

---

### 9. ORIGINALITY REQUIREMENTS (CRITICAL)

⚠️ **DO NOT COPY:**
- Fortnite character designs, skins, or emotes
- Fortnite weapon shapes or names
- Fortnite map layout or POI designs
- Any copyrighted/trademarked imagery

✅ **MUST BE ORIGINAL:**
- Unique silhouette designs
- Original color schemes
- New naming conventions (use provided names)
- Distinct visual language from competitors

If unsure about similarity to existing IP:
- Flag the concern
- Create alternative design
- Document decision rationale

---

### 10. FILE ORGANIZATION

Organize deliverables as follows:

```
Veyra_Assets/
├── Map/
│   ├── SunderedMeridian_BaseMesh.fbx
│   ├── Biomes/
│   │   ├── PrismDunes_Modules.fbx
│   │   ├── BrassfallJungle_Modules.fbx
│   │   └── ... (all 8 biomes)
│   └── POIs/
│       ├── Clockspire.fbx
│       ├── LeviathanDocks.fbx
│       └── ... (all 12 POIs)
├── Characters/
│   ├── BaseArchetypes/
│   │   ├── Wayfinder_Base.fbx
│   │   ├── Forgeborn_Base.fbx
│   │   └── Skyrunner_Base.fbx
│   └── Skins/
│       ├── CrystalVanguard_Set.fbx
│       ├── BrassworksExpedition_Set.fbx
│       └── ... (all 5 sets)
├── Weapons/
│   ├── PulsePeacemaker.fbx
│   ├── ShardStitcher.fbx
│   └── ... (all 13 weapons)
├── Building/
│   ├── Walls/
│   ├── Floors/
│   ├── Ramps/
│   ├── Roofs/
│   └── Arches/
├── Props/
│   ├── Harvestables/
│   ├── LootContainers/
│   ├── Mobility/
│   └── Decorative/
└── Documentation/
    ├── AssetManifest.xlsx
    ├── ReferenceSheets.pdf
    └── SetupNotes.txt
```

---

## FINAL INSTRUCTIONS

1. **Focus ONLY on visual asset creation** - do not write code or game logic
2. **Prioritize quality over quantity** - better to have fewer polished assets than many unfinished ones
3. **Maintain consistent art style** across all assets
4. **Test in Unreal Engine 5.8** if possible to verify compatibility
5. **Document any deviations** from these specifications
6. **Flag originality concerns** immediately

**Estimated Timeline:**
- Week 1-2: Base character archetypes + 3 POIs
- Week 3-4: Remaining POIs + Weapon models
- Week 5-6: Building system + Environmental props
- Week 7-8: All skin sets + Polish/LODs

**Delivery Format:**
- Compressed archive (ZIP/7z) with organized folder structure
- Separate cloud storage link for large files (>2GB)
- Manifest document listing all included assets

---

## CONTACT FOR QUESTIONS

If you need clarification on:
- Design intent → Ask Game Director
- Originality concerns → Ask Legal/Compliance
- Technical specs → Ask Lead Engineer
- Art style → Ask Art Director

**Begin with base character archetypes and The Clockspire POI as proof of concept before proceeding to full production.**
