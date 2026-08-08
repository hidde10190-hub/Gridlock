# Veyra: Shattered Skies - Project Charter

## PROJECT OVERVIEW
**Project Name:** Veyra: Shattered Skies  
**Engine:** Unreal Engine 5.8  
**Genre:** Third-person Battle Royale with Building & Creative Mode  
**Target Platforms:** PC (Primary), Console-ready Architecture, Mobile (Optional Phase 2)  
**Target Rating:** Teen (T) - Family-friendly, no graphic gore  

---

## CORE PILLARS

1. **Original IP Identity**
   - Fully original world, characters, weapons, and aesthetics
   - No Fortnite copyrighted content, names, or protected expression
   - Vibrant heroic fantasy-scifi tone set in the shattered sky-realm of Veyra

2. **Classic Battle Royale Feel**
   - 60-player matches, 15-20 minute duration
   - Drop-in gameplay with harvesting, looting, and shrinking safe zone
   - Fast, responsive grid-based building system
   - Squad play (default 3-player teams)

3. **Multiple Game Modes**
   - Shatter Royale (Classic Build - Ranked/Unranked)
   - Barefront (No-Build variant)
   - Team Surge (Team Respawn)
   - Collapse Skirmish (Small-zone fast matches)
   - Maker Realms (Creative/Map Maker)
   - Training Grounds

4. **Fair Matchmaking with Bot Support**
   - Unranked: Bot fill after 120 seconds for solo queue
   - Ranked: Bot fill after 300 seconds for solo queue
   - Transparent bot identification in backend systems
   - Skill-tiered bot profiles

5. **Live Service Ready**
   - Cosmetic-only monetization (no pay-to-win)
   - UGC moderation pipeline
   - Analytics and anti-cheat foundation
   - Community safety tools

---

## BOT FILL RULES (NON-NEGOTIABLE)

| Queue Type | Trigger Condition | Action |
|------------|------------------|--------|
| **Unranked** | 1 human in queue for 120 seconds | Fill lobby to 60 players with bots, launch match |
| **Ranked** | 1 human in queue for 300 seconds | Fill lobby to 60 players with bots, launch match |

**Additional Rules:**
- Humans always prioritized over bots before match launch
- All bots flagged with `bIsBot = true` in backend
- Bots must have configurable skill profiles (Rookie → Elite)
- Analytics must distinguish human vs bot counts

---

## LEGAL CONSTRAINTS (ABSOLUTE REQUIREMENTS)

### DO NOT USE:
- ❌ "Fortnite" or any Epic Games trademarks
- ❌ Fortnite location names (Tilted Towers, Pleasant Park, etc.)
- ❌ Fortnite mode names (Battle Bus, Victory Royale, Storm, etc.)
- ❌ Fortnite character designs, skins, emotes, or cosmetics
- ❌ Fortnite weapon names or visual designs
- ❌ Fortnite UI iconography or art style
- ❌ Fortnite music, sound effects, or voice lines
- ❌ Any datamined, ripped, or traced Fortnite assets

### MUST CREATE:
- ✅ Original weapon names, designs, and sounds
- ✅ Original map layout, POIs, and biome language
- ✅ Original UI/UX with unique iconography
- ✅ Original music and audio library
- ✅ Original character/faction aesthetics
- ✅ Asset provenance documentation for all content
- ✅ UGC moderation and takedown workflow

### COMPLIANCE CHECKLIST:
- [ ] Trademark search for all major game terms
- [ ] Asset license manifest maintained
- [ ] Commercial use rights verified for all AI-generated content
- [ ] Platform certification requirements documented
- [ ] Privacy policy and EULA prepared
- [ ] Age rating submission plan created

---

## MAP: THE SUNDERED MERIDIAN

**Central Landmark:** The Meridian Core (shattered energy spire)

**12 Named POIs:**
1. The Clockspire
2. Leviathan Docks
3. Starwell Observatory
4. Glassworks Bazaar
5. Drift Citadel
6. Sunken Chorus
7. Reactor Nine
8. Whisper Gardens
9. The Shattered Causeway
10. Vault of Echoes
11. Highwake Station
12. Bloomfield Terrace

**8 Biomes:**
Prism Dunes, Brassfall Jungle, Hollow Tides, Aurora Tundra, Mycelium Reach, Skyharbor Graveyard, Obsidian Steppes, Cinder Lagoon

---

## BUILDING SYSTEM

**Resources:** Lumenwood, Stoneweave, Starsteel  
**Core Pieces:** Wall, Floor, Ramp, Roof, Arch, Window, Door, Device Socket  
**Features:** Grid snapping, turbo build, fast editing, squad permissions, server validation  

**Original Presentation:** Players use "Forge Gauntlets" to shape hardlight structures (diegetic explanation)

---

## WEAPON SYSTEM (13 Original Weapons)

| Weapon | Role | Type |
|--------|------|------|
| Pulse Peacemaker | Sidearm | Energy pistol |
| Shard Stitcher | SMG | Rapid crystal bolts |
| Prism Carbine | Assault | Balanced energy rifle |
| Echo Breaker | Shotgun | Sonic blast |
| Longspine DMR | Marksman | Semi-auto precision |
| Veil Piercer | Sniper | Phase rifle |
| Grav Lance | Tactical | Movement disruption |
| Bloom Caster | Explosive | Bouncing energy petals |
| Arc Loom | Support | Chain-energy beam |
| Tether Mine | Trap | Proximity slow/reveal |
| Blink Grenade | Utility | Short teleport |
| Barrier Capsule | Defense | Deployable shield |
| Healing Chime | Support | Area healing pulse |

**Rarity Tiers:** Crude → Tempered → Awakened → Radiant → Mythforged

---

## TECHNICAL FOUNDATION

- **Language:** C++ (core systems), Blueprints (gameplay content)
- **Networking:** Dedicated server architecture, server-authoritative validation
- **AI:** Behavior Trees, EQS, Navigation System
- **Map Tech:** World Partition, Landscape, PCG assistance
- **VFX:** Niagara
- **Audio:** MetaSound
- **Input:** Enhanced Input System
- **UI:** Common UI framework
- **Performance:** Target 60 FPS on mid-range PC, optimization for consoles

---

## SUCCESS CRITERIA

✅ Fun, responsive core loop matching genre expectations  
✅ Completely original IP with no copyright infringement  
✅ Legal clearance for commercial publishing  
✅ Stable 60-player matches with bot support  
✅ Functional creative mode with moderation tools  
✅ Ranked and unranked queues operating per specification  
✅ Ready for human + AI collaborative production pipeline

---

*This charter serves as the north star for all AI agents and human team members. Any deviation requires Game Director approval.*
