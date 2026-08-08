# Veyra Character & Skin System Design Document

## SYSTEM OVERVIEW

**Purpose:** Create an original, customizable character system with cosmetic-only progression that supports diverse player expression while maintaining combat readability and legal safety.

**Core Principles:**
1. **Original IP Only** - No Fortnite or third-party copyrighted designs
2. **Combat Readability** - Silhouettes must remain clear at combat distances
3. **Cosmetic-Only** - No gameplay advantages from skins
4. **Inclusive Representation** - Diverse body types, ethnicities, and styles
5. **Technical Performance** - Optimized for 60-player matches

---

## CHARACTER BASE MODELS

### Default Operator Bodies (3 Original Archetypes)

All players choose from 3 original character archetypes at game start. These are FREE and always available.

#### 1. The Wayfinder
**Role:** Balanced explorer archetype  
**Body Type:** Medium build, athletic  
**Height:** 180cm (male-presenting), 170cm (female-presenting)  

**Visual Identity:**
- Practical expedition gear in neutral colors
- Modular armor plates on shoulders and chest
- Utility belt with harvesting tools
- Goggles or visor (removable in customization)

**Lore:**
"Wayfinders are trained to navigate the shattered realms of Veyra. They seek the lost fragments of the Meridian Core and chart safe paths through the unstable sky-islands."

**Default Colors:** Olive green, slate grey, tan

**Hitbox Profile:** Standard (balanced for all playstyles)

---

#### 2. The Forgeborn
**Role:** Heavy combat specialist archetype  
**Body Type:** Larger, muscular build  
**Height:** 190cm (male-presenting), 178cm (female-presenting)  

**Visual Identity:**
- Reinforced armor plating on torso and limbs
- Industrial gauntlets (cosmetic only, matches Forge Gauntlet theme)
- Heat-resistant materials
- Welding mask or heavy helmet options

**Lore:**
"Forgeborn operators descend from the ancient builders who constructed the Meridian Spire. Their training emphasizes resilience and defensive tactics."

**Default Colors:** Burnt orange, dark steel, charcoal

**Hitbox Profile:** Standard (same as Wayfinder - visual difference only)

---

#### 3. The Skyrunner
**Role:** Agile mobility specialist archetype  
**Body Type:** Lean, athletic build  
**Height:** 175cm (male-presenting), 165cm (female-presenting)  

**Visual Identity:**
- Lightweight aerodynamic suit
- Minimal armor, maximum mobility aesthetic
- Wing-like cape attachments (cosmetic flutter effect)
- Streamlined helmet designs

**Lore:**
"Skyrunners mastered the wind currents of Veyra before the Shattering. They excel at rapid rotation and vertical combat."

**Default Colors:** Sky blue, white, silver accents

**Hitbox Profile:** Standard (all archetypes use identical hitboxes)

---

### Hitbox Standardization

**CRITICAL:** All character models use IDENTICAL hitboxes regardless of visual appearance.

| Hitbox Zone | Size (units) | Damage Multiplier |
|-------------|--------------|-------------------|
| Head | 22 radius sphere | 2.0x |
| Torso | 45 x 60 x 25 box | 1.0x |
| Arms | 12 radius cylinders | 0.8x |
| Legs | 14 radius cylinders | 0.8x |
| Total Height | 190 units | N/A |

**Notes:**
- Hitboxes are server-authoritative
- Visual model differences do NOT affect hitbox size
- All archetypes have same movement speed, jump height, sprint speed
- Any perceived advantage is purely psychological

---

## CUSTOMIZATION SYSTEM

### Customization Categories

Players can mix and match the following categories independently:

#### 1. Head/Helmet
- Full helmets
- Open-face helmets
- Visors and goggles
- Hats and caps (no stat bonuses)
- Hair styles (when helmet off)
- Facial features

#### 2. Torso/Chest
- Armor plates
- Chest pieces
- Jackets and coats
- Backpacks (cosmetic size variations)
- Cape attachments

#### 3. Arms/Gauntlets
- Armored sleeves
- Gauntlet styles (ties into Forge Gauntlet lore)
- Gloves
- Wrist devices

#### 4. Legs/Lower Body
- Armored pants
- Utility belts
- Knee pads
- Boot styles

#### 5. Full Body Suits
- Complete outfit replacements
- Themed sets (biome-specific, faction-based)
- Special event costumes

#### 6. Back Bling (Original Name: "Resonance Cores")
- Floating crystal formations
- Miniature machinery
- Energy auras
- Small companion drones (non-combat)
- Capes and wings

#### 7. Harvesting Tools (Original: "Matter Shapers")
- Crystal pickaxes
- Energy blades
- Sonic resonators
- Gravity hammers
- Plasma cutters

#### 8. Contrails (Original: "Aether Trails")
- Visual effects when skydiving/gliding
- Color trails
- Particle effects
- Elemental auras
- Geometric patterns

#### 9. Emotes (Original: "Signal Gestures")
- Dance emotes
- Taunt emotes
- Cooperative emotes (high-five, team cheer)
- Item spawns (sit on chair, hold boombox equivalent)
- Original animations only

#### 10. Victory Poses (Original: "Triumph Stances")
- End-of-match celebration animations
- Squad poses
- Solo poses
- Weapon flourishes

---

## SKIN RARITY SYSTEM

### Rarity Tiers (Matching Weapon System)

| Rarity | Color | Acquisition Method | Example Themes |
|--------|-------|-------------------|----------------|
| Crude | Grey | Default, basic unlocks | Simple uniforms, basic gear |
| Tempered | Green | Battle Pass free track, challenges | Biome explorers, faction scouts |
| Awakened | Blue | Battle Pass premium, item shop | Specialized operatives, elite units |
| Radiant | Purple | Limited events, high-tier BP | Legendary heroes, ancient champions |
| Mythforged | Gold/Orange | Tournament rewards, ultra-rare | Unique collaborations, championship skins |

### Rarity Restrictions
- **Crude/Tempered:** Simple materials, limited VFX
- **Awakened:** Moderate VFX, custom animations allowed
- **Radiant:** Enhanced VFX, unique sound effects, custom emotes
- **Mythforged:** Maximum VFX, animated elements, exclusive features

---

## ORIGINAL SKIN LINES (Launch Collection)

### Set 1: "Meridian Explorers" (Tempered - Awakened)

**Theme:** Operators equipped to investigate the shattered Meridian Core

**Skins in Set:**
1. **Core Seeker** (Tempered)
   - Hazard suit with radiation shielding
   - Geiger counter props
   - Crystal sample containers on belt
   
2. **Rift Walker** (Awakened)
   - Suit with dimensional instability effects
   - Glowing cracks in armor
   - Teleportation trail contrail
   
3. **Stabilizer Prime** (Radiant)
   - Heavy containment suit
   - Energy dampening field VFX
   - Animated helmet display

**Unlock Method:** Complete "Explore the Meridian Core" challenge chain

---

### Set 2: "Biome Specialists" (Tempered - Radiant)

**Theme:** Operators adapted to specific Veyran biomes

**Skins in Set:**

1. **Prism Ranger** (Tempered) - Prism Dunes
   - Reflective armor deflects harsh light
   - Sand filtration mask
   - Crystal harvesting tools

2. **Jungle Forger** (Tempered) - Brassfall Jungle
   - Heat-resistant jungle gear
   - Vine-cutting machete prop
   - Steam vent detection equipment

3. **Tide Caller** (Awakened) - Hollow Tides
   - Waterproof amphibious suit
   - Bioluminescent markings
   - Water-breathing apparatus (cosmetic)

4. **Frost Seer** (Awakened) - Aurora Tundra
   - Insulated arctic armor
   - Aurora-viewing visor
   - Ice-crystal formations on shoulders

5. **Spore Singer** (Radiant) - Mycelium Reach
   - Symbiotic fungal armor
   - Spore cloud aura VFX
   - Animated mushroom cap backpack

6. **Sky Captain** (Radiant) - Skyharbor Graveyard
   - Vintage aviator meets futuristic pilot
   - Functional-looking parachute pack
   - Wind-swept cape

7. **Obsidian Sentinel** (Radiant) - Obsidian Steppes
   - Volcanic rock-textured armor
   - Lava glow cracks
   - Heat distortion VFX

8. **Cinder Hunter** (Awakened) - Cinder Lagoon
   - Tropical combat gear
   - Lava-proof boots
   - Thermal imaging visor

**Unlock Method:** Purchase individual skins or complete biome exploration challenges

---

### Set 3: "Ancient Factions" (Awakened - Mythforged)

**Theme:** Descendants of Veyra's lost civilizations

**Skins in Set:**

1. **Clockwork Scholar** (Awakened)
   - Faction: Keepers of Time (Clockspire guardians)
   - Gear-driven armor pieces
   - Rotating clock face chest emblem
   - Tick-tock sound effects on movement

2. **Leviathan Binder** (Radiant)
   - Faction: Tide Masters (ancient ship commanders)
   - Barnacle-encrusted ceremonial armor
   - Ghostly ship wheel back bling
   - Ocean wave contrail

3. **Starcaller Mystic** (Radiant)
   - Faction: Observatory Sages (Starwell scholars)
   - Robes with constellation patterns
   - Floating telescope back bling
   - Starfield aura

4. **Glass Shaper** (Awakened)
   - Faction: Bazaar Artisans (crystalline crafters)
   - Translucent armor pieces
   - Prismatic light refraction VFX
   - Glass-shaping tool harvesting implement

5. **Citadel Warden** (Radiant)
   - Faction: Drift Guardians (mobile fortress defenders)
   - Heavy rotating turret armor
   - Shield generator back bling
   - Energy barrier emote

6. **Chorus Conductor** (Mythforged)
   - Faction: Sunken Choir (amphitheater performers)
   - Flowing water-like robes
   - Musical note particle effects
   - Harmonic resonance sound aura
   - Exclusive: Orchestra emote set

**Unlock Method:** Battle Pass premium track or special event completion

---

### Set 4: "Modern Operatives" (Crude - Awakened)

**Theme:** Contemporary factions operating in present-day Veyra

**Skins in Set:**

1. **Vanguard Recruit** (Crude) - Free default option
   - Basic training uniform
   - Minimal armor
   - Standard issue gear

2. **Recon Specialist** (Tempered)
   - Camouflage patterns per biome
   - Sensor equipment
   - Scout drone back bling

3. **Assault Leader** (Awakened)
   - Heavy combat armor
   - Tactical display helmet
   - Command insignia

4. **Support Medic** (Awakened)
   - Medical pouches and equipment
   - Red cross equivalent symbol (original design)
   - Healing drone back bling
   - Revive animation flourish

**Unlock Method:** Free progression track, no paywall

---

### Set 5: "Legendary Heroes" (Radiant - Mythforged)

**Theme:** Unique characters with deep lore connections

**Skins in Set:**

1. **The Last Architect** (Mythforged)
   - Ancient builder of the Meridian Spire
   - Reality-shaping gauntlets (enhanced VFX)
   - Floating blueprint back bling
   - Exclusive: Building piece skin override
   - Price: 2000 Veyra Coins (premium currency)

2. **Shatterborn Champion** (Radiant)
   - Survivor of the original Shattering event
   - Scarred armor with energy leaks
   - Fragmented reality aura
   - Exclusive: Dimensional rift emote

3. **Void Walker** (Mythforged)
   - Mysterious figure from outside Veyra
   - Darkness-absorbing suit
   - Void portal contrail
   - Exclusive: Disappear/reappear emote

**Unlock Method:** Item shop rotation or special bundles

---

## PROGRESSION SYSTEMS

### Battle Pass Structure ("Veyra Journey Pass")

**Duration:** 10 weeks per season  
**Free Track:** 50 tiers  
**Premium Track:** 100 tiers (additional 50)  
**Price:** 950 Veyra Coins (~$9.50 USD)

**Free Track Rewards:**
- 3 Tempered skins
- 2 Awakened weapons skins
- 1 Awakened harvesting tool
- Veyra Coins earned back: 300 (partial refund)
- Various cosmetics (back blings, contrails, emotes)

**Premium Track Rewards:**
- 5 Awakened skins
- 2 Radiant skins
- 1 Mythforged skin (tier 100)
- Full weapon skin sets
- Exclusive emote sets
- Veyra Coins earned back: 1300 (more than cost if completed)
- Early access to new features

**Battle Pass XP Sources:**
- Daily challenges: 500-2000 XP
- Weekly challenges: 3000-10000 XP
- Match completion: 100-500 XP
- Placement bonuses: up to 1000 XP
- Elimination bonuses: 50 XP per elimination

---

### Challenge System

**Daily Challenges (3 per day, refresh every 24h):**
- "Play 3 matches" - 500 XP
- "Get 5 eliminations with SMGs" - 750 XP
- "Harvest 500 Lumenwood" - 500 XP
- "Place top 10 in Ranked" - 1000 XP
- "Build 50 structures" - 500 XP

**Weekly Challenges (5 per week, refresh every Monday):**
- "Visit 8 different POIs" - 3000 XP
- "Deal 10,000 damage" - 5000 XP
- "Win 3 matches in Trio mode" - 7500 XP
- "Complete 10 building edits" - 2000 XP
- "Survive to final zone 5 times" - 4000 XP

**Seasonal Milestones (permanent until completed):**
- "Play 100 matches" - Rare skin
- "Get 500 total eliminations" - Awakened weapon wrap
- "Win 25 matches" - Exclusive banner
- "Reach max rank in Ranked" - Mythforged skin variant

---

## ITEM SHOP SYSTEM

### Shop Rotation

**Daily Items (rotate every 24h):**
- 4-6 cosmetic items
- At least 1 skin (Tempered-Awakened)
- Mix of back blings, contrails, emotes
- Prices: 200-1200 Veyra Coins

**Featured Items (rotate every 3-7 days):**
- 2-3 premium items
- At least 1 Radiant skin or set
- Exclusive collaboration items (if any)
- Prices: 1500-2500 Veyra Coins

**New Release Fridays:**
- New skin sets debut on Fridays
- Limited-time availability windows
- Special launch pricing (10-20% discount first 48h)

### Pricing Structure

| Item Type | Crude | Tempered | Awakened | Radiant | Mythforged |
|-----------|-------|----------|----------|---------|------------|
| Skin | 200 | 500 | 800 | 1500 | 2500+ |
| Back Bling | 100 | 200 | 400 | 600 | 1000+ |
| Harvesting Tool | 100 | 300 | 500 | 800 | 1200+ |
| Contrail | 100 | 200 | 400 | 700 | 1000+ |
| Emote | 100 | 200 | 400 | 600 | 800+ |
| Full Set Bundle | - | 1500 | 2000 | 3000 | 5000+ |

**Currency Conversion:**
- 1,000 Veyra Coins = $9.99 USD
- 2,800 Veyra Coins = $24.99 USD
- 5,000 Veyra Coins = $39.99 USD
- 13,500 Veyra Coins = $99.99 USD

---

## TECHNICAL IMPLEMENTATION

### Character Model Specs

**Polygon Budget:**
- Base character: 15,000 triangles
- Full outfit with accessories: 25,000 triangles max
- LOD0 (0-50m): Full detail
- LOD1 (50-150m): 50% reduction
- LOD2 (150-300m): 25% reduction
- LOD3 (300m+): 10% reduction

**Texture Resolution:**
- Base color: 2048x2048 (head/torso), 1024x1024 (limbs)
- Normal map: 2048x2048
- Roughness/Metallic: 1024x1024
- Emissive (for VFX): 1024x1024

**Material Strategy:**
- Master material with instance parameters
- Dynamic color changes via material instances
- VFX driven by material parameters
- Runtime virtual texturing for variety

---

### Skeleton & Animation

**Skeleton Structure:**
- Single master skeleton for all humanoids
- 65 bones total (including facial bones)
- Compatible with all armor types
- Supports prop attachments

**Animation Sets:**
- Base movement (idle, walk, run, sprint, crouch, prone)
- Combat (aim, fire, reload, melee)
- Building (place, edit, harvest)
- Interaction (open doors, pick up items, revive)
- Emotes (custom per skin tier)
- Victory poses

**Blend Space Configuration:**
- 8-directional movement blending
- Aim offset layer for independent upper body rotation
- Additive layers for injured states, status effects
- Montage system for discrete actions

---

### Replication Strategy

**Replicated Properties:**
- Character location/rotation (high priority)
- Movement state (walking, falling, swimming)
- Current weapon
- Health/shield values
- Active status effects
- Cosmetic loadout (once per match, low priority)

**Optimization Techniques:**
- Cosmetic details replicated only to nearby players (<100m)
- VFX intensity scales with network relevance
- Distant players use simplified cosmetic variants
- Client-side prediction for own character

---

## ACCESSIBILITY & INCLUSIVITY

### Body Diversity

**Offered Options:**
- Multiple body type choices (not locked to gender)
- Height sliders (cosmetic only, no hitbox change)
- Diverse skin tones (full spectrum)
- Various hair textures and styles
- Facial feature customization

### Accessibility Features

**Colorblind Support:**
- All rarity colors have secondary indicators (icons, patterns)
- Colorblind modes adjust UI and cosmetic colors
- Test skins in all colorblind modes before approval

**Sensory Considerations:**
- Toggle for intense VFX (epilepsy safety)
- Volume controls for emote audio
- Warning for flashing effects in skin descriptions
- Option to disable other players' certain VFX

### Cultural Sensitivity

**Review Process:**
- No real-world religious symbols without explicit permission
- No culturally significant patterns used out of context
- Consult cultural experts for inspired designs
- Avoid stereotypical representations

**Community Feedback:**
- Public preview period for controversial skins
- Willingness to modify or remove problematic content
- Clear reporting system for offensive content

---

## LEGAL COMPLIANCE

### Originality Checklist

For Every Skin/Cosmetic:
- [ ] Design created from scratch, not traced from existing IP
- [ ] Name is original, not similar to Fortnite or other games
- [ ] Color scheme doesn't copy iconic protected characters
- [ ] Silhouette is distinct from famous copyrighted characters
- [ ] No real-world brand logos without licensing
- [ ] No celebrity likenesses without permission
- [ ] Asset provenance documented in manifest

### Trademark Safety

**Prohibited Terms in Names:**
- "Fortnite" or variations
- "Victory Royale", "Battle Bus", "Storm"
- Location names from protected games
- Real-world trademarked terms without license

**Approved Naming Conventions:**
- Use Veyra-specific terminology (Meridian, Aether, Shattered, etc.)
- Biome-inspired names (Prism, Cinder, Obsidian, etc.)
- Faction-based names (Keeper, Warden, Seeker, etc.)
- Original compound words (Skyrunner, Forgeborn, Wayfinder)

### Collaboration Guidelines

If collaborating with external IP:
- Must have written licensing agreement
- Must fit within Veyra's tone and rating
- Must not dominate the item shop
- Must be clearly labeled as collaboration
- Legal team must approve all assets

---

## UGC SKIN SYSTEM (Future Phase)

### Creator Economy Roadmap

**Phase 2 Feature:** Allow community creators to submit original skins

**Requirements:**
- Submission through official portal
- Legal attestation of originality
- Technical specification compliance
- Community voting period
- Developer review and approval
- Revenue share for accepted items ( TBD %)

**Moderation Pipeline:**
1. Automated copyright scan
2. Human reviewer assessment
3. Legal team clearance for borderline cases
4. Community feedback period
5. Final approval/rejection
6. Implementation with creator credit

**Quality Standards:**
- Must meet technical specs (poly count, textures)
- Must follow art direction guidelines
- Must not violate any policies
- Must be fully original or properly licensed

---

## METRICS & ANALYTICS

### Tracking Points

**Player Behavior:**
- Skin usage rates (% of players wearing each skin)
- Average Veyra Coin spend per player
- Battle Pass completion rates
- Item shop conversion rates
- Most popular customization categories

**Revenue Metrics:**
- Daily/weekly/monthly revenue
- Average revenue per user (ARPU)
- Lifetime value (LTV) projections
- Bundle vs individual purchase ratios

**Engagement Metrics:**
- Daily active users (DAU)
- Session length correlation with cosmetics owned
- Retention rates vs Battle Pass ownership
- Social features usage (showcasing skins)

### A/B Testing Framework

**Test Variables:**
- Pricing points for different rarities
- Bundle compositions
- Battle Pass XP requirements
- Shop rotation frequency
- Challenge difficulty levels

**Success Criteria:**
- Revenue targets met without P2W complaints
- Player satisfaction scores maintained
- No significant balance issues introduced
- Positive community sentiment

---

## LAUNCH PLAN

### Pre-Launch (Month -2 to 0)

**Month -2:**
- Finalize base character models
- Complete first 3 skin sets
- Implement customization UI
- Begin Battle Pass structure testing

**Month -1:**
- Create 5 additional skin sets
- Implement item shop backend
- Test replication with 60 players
- Security audit for exploit prevention

**Launch Week:**
- Deploy initial 500+ cosmetic items
- Activate Battle Pass Season 1
- Open item shop with full rotation
- Monitor for bugs and exploits
- Community feedback collection

### Post-Launch (Month 1+)

**Monthly Cadence:**
- New skin set releases (weeks 1 & 3)
- Battle Pass progression monitoring
- Item shop optimization based on data
- Community request consideration

**Quarterly Updates:**
- Major skin set launches
- Potential collaboration announcements
- System improvements based on feedback
- Balance adjustments if needed

**Seasonal Events:**
- Holiday-themed skins (original designs)
- Anniversary celebrations
- Tournament-exclusive rewards
- Limited-time game mode cosmetics

---

*This document will evolve with production. All cosmetic designs must pass legal review before implementation.*
