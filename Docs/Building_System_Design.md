# Veyra: Shattered Skies - Building System Design Document

## SYSTEM OVERVIEW

**Purpose:** Implement a fast, responsive, grid-based building system that captures the classic battle royale building feel while using original presentation, naming, and mechanics.

**Core Design Pillars:**
1. **Speed & Responsiveness** - Instant feedback, minimal input lag
2. **Skill Expression** - High skill ceiling with accessible entry point
3. **Server Authority** - Prevent cheating while maintaining feel
4. **Original Identity** - "Forge Gauntlet" hardlight construction theme
5. **Combat Integration** - Building must work seamlessly with gunplay

---

## BUILDING LORE & PRESENTATION

### Diegetic Explanation

Players wield **"Forge Gauntlets"** - ancient devices that manipulate residual energy from the Meridian Core to construct hardlight structures.

**Lore Text:**
*"The Forge Gauntlets were once used by the Architects who built the Meridian Spire. Now, operators use these relics to shape hardlight into defensive structures mid-combat. The gauntlets channel ambient Aether energy, converting harvested materials into temporary solid constructs."*

### Visual Theme

- **Building Animation:** Gauntlets project holographic blueprint, then materialize structure
- **Structure Appearance:** Semi-translucent hardlight with energy edges
- **Material Differences:** Each resource type changes color/texture of hardlight
- **Destruction:** Structures shatter into light particles, not debris

### Original Terminology

| Classic Term | Veyra Equivalent |
|--------------|------------------|
| Building | Forging / Construction |
| Build Pieces | Hardlight Constructs |
| Edit | Reshape / Reconfigure |
| Build Mode | Forge Mode |
| Mats/Resources | Aether Shards |
| Wood | Lumenwood (crystalline) |
| Stone | Stoneweave (mineral) |
| Metal | Starsteel (rare alloy) |

---

## CORE BUILD PIECES

### Primary Structure Types

All pieces snap to a **100-unit grid** (1 unit = 1cm in Unreal Engine).

#### 1. Wall
**Cost:** 1 Material Unit  
**Health:** Varies by material  
**Build Time:** 0.1s (turbo: instant after first)

**Properties:**
- Dimensions: 400 units wide x 400 units tall x 10 units thick
- Snap points: 4 edges + center for door/window edits
- Default edit options: Doorway, Window, Half-wall, Arrow slot

**Use Cases:**
- Immediate cover from gunfire
- Blocking enemy ramps
- Creating room divisions
- Defensive boxing

---

#### 2. Floor (Platform)
**Cost:** 1 Material Unit  
**Health:** Varies by material  
**Build Time:** 0.1s

**Properties:**
- Dimensions: 400 x 400 x 10 units
- Snap points: 4 edges + 4 corners
- Can be placed in mid-air if adjacent to existing structure
- Default edit options: Trap door, Half-floor, Quarter-floor

**Use Cases:**
- Bridging gaps
- Creating high ground
- Blocking enemy below
- Platforming routes

---

#### 3. Ramp (Stair)
**Cost:** 1 Material Unit  
**Health:** Varies by material  
**Build Time:** 0.1s

**Properties:**
- Dimensions: 400 wide x 400 long (diagonal) x 400 tall
- Angle: ~45 degrees
- Snap points: Bottom edge, top edge, side connections
- Default edit options: None (ramp is solid slope)

**Use Cases:**
- Gaining elevation
- Rushing enemies
- Escape route upward
- Countering enemy ramps

---

#### 4. Roof (Slope/Cone)
**Cost:** 1 Material Unit  
**Health:** Varies by material  
**Build Time:** 0.1s

**Properties:**
- Dimensions: 400 x 400 base, 200 units tall
- Pyramidal shape with flat peak option
- Snap points: 4 base edges
- Default edit options: Open peak, Side opening

**Use Cases:**
- Capping builds (prevents enemy high ground)
- Cover from above
- Aesthetic finishing
- Third-party protection

---

#### 5. Arch (Frame)
**Cost:** 1 Material Unit  
**Health:** Slightly lower than wall  
**Build Time:** 0.1s

**Properties:**
- Dimensions: 400 wide x 400 tall x 10 thick
- Large central opening (~60% of frame)
- Snap points: Same as wall
- Default edit options: Different arch shapes

**Use Cases:**
- Quick cover with visibility
- Framing doorways/windows
- Faster to place than edited walls
- Aesthetic builds

---

### Insert Pieces (Edit-Only)

These are created by editing primary pieces:

#### 6. Window Insert
- Created from Wall or Arch edit
- Provides shooting lane with cover
- Can be shot through (reduced damage)
- Cost: Free (uses parent piece health)

#### 7. Door Insert
- Created from Wall edit
- Can be opened/closed (0.3s animation)
- Provides full cover when closed
- Creates sound cue when toggled

#### 8. Device Socket
- Special edit option on any piece
- Allows placement of traps/devices
- Costs additional materials
- Examples: Spike trap, Launch pad, Turret mount

---

## MATERIAL SYSTEM

### Three Original Materials

#### 1. Lumenwood (Crystal)
**Rarity:** Common  
**Spawn Rate:** ~60% of harvesting nodes  
**Color:** Translucent amber/gold with crystalline facets

**Properties:**
- Health: 100 HP per piece
- Build Speed: Fastest (0.1s base)
- Harvest Yield: 20-40 per node
- Decay Rate: None (permanent until destroyed)
- Visual: Glowing crystal lattice

**Best Uses:**
- Early game rushes
- Quick defensive boxes
- When speed matters more than durability
- Bait structures (low health breaks easily)

---

#### 2. Stoneweave (Mineral)
**Rarity:** Uncommon  
**Spawn Rate:** ~30% of harvesting nodes  
**Color:** Opaque grey-blue with woven mineral patterns

**Properties:**
- Health: 200 HP per piece
- Build Speed: Medium (0.15s base)
- Harvest Yield: 20-40 per node
- Decay Rate: None
- Visual: Solid stone with glowing vein patterns

**Best Uses:**
- Mid-game holds
- Sustained build battles
- Better durability without heavy cost
- Balanced offense/defense

---

#### 3. Starsteel (Alloy)
**Rarity:** Rare  
**Spawn Rate:** ~10% of harvesting nodes + high-tier POIs  
**Color:** Metallic silver-purple with star-like speckles

**Properties:**
- Health: 400 HP per piece
- Build Speed: Slowest (0.2s base)
- Harvest Yield: 10-20 per node
- Value: 2x Lumenwood/Stoneweave in crafting
- Visual: Reflective metal with embedded starlight

**Best Uses:**
- Late-game final circles
- Critical defensive positions
- When mats are abundant
- Psychological intimidation (shows experience)

---

### Material Comparison Table

| Property | Lumenwood | Stoneweave | Starsteel |
|----------|-----------|------------|-----------|
| Base Health | 100 | 200 | 400 |
| Build Time | 0.10s | 0.15s | 0.20s |
| Harvest/Node | 20-40 | 20-40 | 10-20 |
| Max Stack | 999 | 999 | 999 |
| Rarity Weight | 60% | 30% | 10% |
| Destruction VFX | Crystal shatter | Rock crumble | Metal fragments |
| Placement Sound | Crystalline chime | Stone thud | Metal clang |

---

## PLACEMENT MECHANICS

### Grid Snapping

**Grid Size:** 100 units (1 meter)  
**Snap Tolerance:** 10 units (player can be slightly off and still snap)  
**Rotation Increment:** 90 degrees (4 rotations)

**Snap Priority Order:**
1. Existing structure edges (highest priority)
2. Ground terrain
3. Other snap targets (props, specific map objects)

**Ghost Piece System:**
- Shows preview before placement
- Green tint = valid placement
- Red tint = invalid (blocked, no line of sight, insufficient mats)
- Shows material type in preview
- Displays cost in corner

---

### Placement Validation (Server-Side)

**Checks Performed:**
1. **Material Check:** Player has sufficient resources
2. **Line of Sight:** No solid objects blocking placement location
3. **Collision Check:** Won't spawn inside players/props
4. **Grid Alignment:** Properly snaps to grid
5. **Build Limit:** Not exceeding max structures per player
6. **Zone Check:** Not in excluded area (spawn islands, etc.)
7. **Anti-Cheat:** Reasonable placement rate (max 5 pieces/second)

**Response Times:**
- Client prediction: Instant (visual feedback)
- Server validation: < 50ms round trip
- Correction: If server rejects, client removes ghost piece

---

### Turbo Building

**Activation:** Hold build button after placing first piece  
**Behavior:** Continuously places pieces while aiming at valid locations  
**Rate Limit:** Max 4 pieces per second (prevent spam exploits)  
**Material Consumption:** Deducts per piece placed

**Input Buffer:**
- Queue next piece during placement animation
- Smooths out network latency
- Maintains flow state for experienced players

---

### Context-Sensitive Placement

The game automatically suggests optimal piece type based on:

**Aiming at Ground:** → Floor suggestion  
**Aiming at Wall Edge:** → Wall suggestion  
**Aiming at Ramp Surface:** → Ramp suggestion  
**Aiming Upward:** → Ramp or Floor suggestion  
**Aiming Downward:** → Floor suggestion  

**Manual Override:** Player can cycle through piece types before confirming

**Quick Bindings:**
```
PC Default:
- Q = Cycle piece type (Wall → Floor → Ramp → Roof → Arch)
- Right Click = Rotate piece
- Left Click = Place piece
- R = Reset rotation
- V = Toggle turbo build
- Mouse Wheel = Select material (if multiple available)
```

---

## EDITING SYSTEM

### Edit Flow

**Step 1: Enter Edit Mode**
- Press Edit key (default: E when looking at own piece)
- Highlights editable pieces within range (5m)
- Shows available edit patterns

**Step 2: Select Pattern**
- Grid overlay appears on selected piece
- Choose which sections to remove/keep
- Preview shows resulting shape

**Step 3: Confirm Edit**
- Press confirm button
- Piece reshapes instantly
- Cooldown: 0.25s before another edit on same piece

**Step 4: Exit Edit Mode**
- Automatically exits after confirmation
- Or press cancel to abort

---

### Available Edit Patterns

#### Wall Edits:
1. **Doorway** - Remove center section (creates door-sized opening)
2. **Window** - Remove upper center (shooting lane with cover)
3. **Half-Wall** - Remove top half
4. **Quarter-Wall** - Remove top 3/4
5. **Arrow Slot** - Narrow horizontal slit
6. **Large Opening** - Remove most of wall, leave frame

#### Floor Edits:
1. **Trap Door** - Remove center square (drop-down access)
2. **Half-Floor** - Remove front or back half
3. **Quarter-Floor** - Remove one quadrant
4. **Corner Cut** - Remove one corner triangle

#### Ramp Edits:
1. **Half-Ramp** - Shorten ramp height by 50%
2. **Quarter-Ramp** - Shorten ramp height by 75%
3. **Split Ramp** - Create two narrower ramps side-by-side
4. **Wide Ramp** - Remove side rails for full width

#### Roof Edits:
1. **Open Peak** - Remove top section
2. **Side Opening** - Remove one side slope
3. **Front Opening** - Remove front slope
4. **Full Open** - Leave only corner supports

---

### Edit Permissions

**Solo Mode:**
- Player can edit their own pieces freely
- Cannot edit enemy pieces
- Cannot edit neutral/map pieces

**Squad Mode:**
- Squad members can edit each other's pieces
- Option to lock specific pieces (prevent accidental edits)
- Edit lock indicator visible to squad
- Last-edit-wins during conflicts (with 0.1s grace period)

**Creative Mode:**
- Map owner has full edit rights
- Assigned builders can edit designated zones
- Visitors cannot edit (view-only mode)

---

### Edit Reset

**Function:** Return edited piece to original unedited state  
**Cost:** Free  
**Cooldown:** 0.5s after initial edit confirmation  
**Use Case:** Fix mistakes, adapt to changing combat situations

---

## STRUCTURAL INTEGRITY (Optional Advanced Feature)

### Lite SI System (Recommended for MVP)

**Basic Rules:**
1. Pieces require support connection to "ground" (terrain or foundation)
2. Maximum overhang: 3 pieces without vertical support
3. Unsupported pieces take 2x damage and collapse after 10s

**Visual Indicators:**
- Orange glow = weakly supported
- Red glow = will collapse soon
- No glow = fully supported

**Exemptions:**
- First 5 seconds after placement (grace period)
- Pieces connected to terrain directly
- Final circle (SI disabled to force fights)

---

### Full SI System (Post-Launch Consideration)

**Advanced Features:**
- Real-time stress calculation per piece
- Chain reactions when support destroyed
- Weight limits based on material
- Reinforcement cores (special item that strengthens connections)

**Decision:** Defer to Phase 2 unless playtesting demands earlier implementation

---

## COMBAT INTEGRATION

### Piece Health & Destruction

**Damage Sources:**
- Weapon fire (varies by weapon type)
- Explosives (high damage, AoE)
- Environmental hazards (lava, energy surges)
- Collapse damage (from SI system if enabled)

**Damage Values by Weapon Type:**

| Weapon Category | Damage vs Lumenwood | vs Stoneweave | vs Starsteel |
|-----------------|---------------------|---------------|--------------|
| Energy Pistol | 40 | 20 | 10 |
| SMG (per shot) | 15 | 8 | 4 |
| Assault Rifle (per shot) | 25 | 12 | 6 |
| Shotgun (per pellet) | 30 | 15 | 7 |
| Sniper (body) | 200 | 100 | 50 |
| Explosive (direct) | 800 | 400 | 200 |
| Explosive (splash) | 400 | 200 | 100 |

**Destruction Thresholds:**
- Lumenwood: Destroyed at 0 HP (instant break)
- Stoneweave: Cracks at 50 HP, breaks at 0 HP
- Starsteel: Cracks at 100 HP, chips at 200 HP, breaks at 0 HP

---

### Build Fighting Scenarios

#### 1. Ramp Rush
**Scenario:** Attacker builds ramps toward defender's position

**Counter Options:**
- Shoot attacker during ramp placement (vulnerable moments)
- Build walls perpendicular to block ramp direction
- Edit windows for shots while maintaining cover
- Use explosives to destroy ramp chain
- Build own ramp for high ground contest

**Skill Expression:**
- Faster ramp placement wins
- Proper ramp rotation (side-to-side zigzag)
- Timing shots between enemy placements
- Using arch pieces for faster coverage

---

#### 2. Box Defense
**Scenario:** Defender creates 4-wall box with roof

**Attacker Options:**
- Shoot through walls (whittling health)
- Edit opponent's walls if possible (team modes)
- Use explosives to breach
- Build own box adjacent for close engagement
- Wait for zone to force movement

**Defender Options:**
- Edit windows for return fire
- Prepare escape route (floor edit for drop)
- Heal during lull in combat
- Pre-build exit ramp for counter-rush

---

#### 3. High Ground Retake
**Scenario:** Enemy has elevated position, player below

**Retake Strategies:**
- Ramp rush with wall placements for cover
- Use launch pads/gravity lifts for rapid ascent
- Destroy enemy ramp base, forcing rebuild
- Flank using terrain instead of direct build-up
- Third-party intervention during fight

**Defense Strategies:**
- Shoot downward through edited floors
- Knock attacking ramps as they approach
- Maintain mat advantage for longer build-fight
- Zone positioning to limit attack angles

---

### Input Buffering & Feel Tuning

**Critical Settings for Responsive Feel:**

| Setting | Recommended Value | Purpose |
|---------|-------------------|---------|
| Input Buffer Window | 100ms | Queue inputs during animations |
| Placement Grace Period | 50ms | Allow slight timing variations |
| Edit Confirm Delay | 0ms | Instant on button release |
| Network Prediction | Client-side | Show own builds immediately |
| Correction Smoothing | 75ms | Soft correction if server disagrees |
| Turbo Repeat Rate | 4/sec | Maximum sustainable pace |

**Feel Testing Checklist:**
- [ ] Can place 4 walls + roof + ramp in under 2 seconds
- [ ] Edit + confirm feels instant
- [ ] No perceived input lag on LAN conditions
- [ ] Turbo building flows smoothly
- [ ] Piece cycling is quick and intuitive
- [ ] Recovery from failed placements is fast

---

## TECHNICAL IMPLEMENTATION

### Data Structures

#### FBuildPieceData (C++ Struct)
```cpp
USTRUCT(BlueprintType)
struct FBuildPieceData
{
    GENERATED_BODY()

    UPROPERTY()
    EBuildPieceType PieceType; // Wall, Floor, Ramp, Roof, Arch

    UPROPERTY()
    EBuildMaterial Material; // Lumenwood, Stoneweave, Starsteel

    UPROPERTY()
    int32 Health;

    UPROPERTY()
    int32 MaxHealth;

    UPROPERTY()
    FVector Location;

    UPROPERTY()
    FRotator Rotation;

    UPROPERTY()
    FGuid OwnerId; // Player who built this

    UPROPERTY()
    FGuid SquadId; // For permission checks

    UPROPERTY()
    float TimePlaced;

    UPROPERTY()
    bool bIsEdited;

    UPROPERTY()
    EEditPattern EditPattern;
};
```

#### FBuildGridCell (Spatial Partitioning)
```cpp
USTRUCT()
struct FBuildGridCell
{
    GENERATED_BODY()

    // Grid cell size: 100x100x400 units
    UPROPERTY()
    TArray<FBuildPieceData*> PiecesInCell;

    UPROPERTY()
    bool bHasValidPlacement;

    UPROPERTY()
    uint8 SupportCount; // For SI calculations
};
```

---

### Networking Strategy

#### Replication Graph Setup

**High Priority (replicate to all nearby clients):**
- Piece placement events
- Piece destruction events
- Health changes from damage
- Edit confirmations

**Medium Priority (replicate to relevant clients):**
- Ghost piece previews (own player only)
- Material consumption
- Build animations

**Low Priority (owner client only):**
- Input queuing
- Local prediction
- Camera shake from nearby destruction

---

#### Server Reconciliation Flow

```
Client Action Sequence:
1. Player presses build button
2. Client predicts success, shows ghost → solid
3. Client sends RPC to server: "BuildPiece(params)"
4. Server validates all checks
5a. Success: Server replicates new piece to all clients
5b. Failure: Server sends rejection, client corrects

Timing Budget:
- Client prediction: 0ms (instant)
- RPC transmission: 20-50ms (typical ping)
- Server validation: <10ms
- Replication back: 20-50ms
- Total perceived delay: <100ms (acceptable)
```

---

### Performance Optimization

#### LOD Strategy for Build Pieces

| Distance | Detail Level | Update Frequency |
|----------|--------------|------------------|
| 0-50m | Full geometry, full physics | Every frame |
| 50-150m | Reduced poly count | 30 Hz |
| 150-300m | Simple collision only | 10 Hz |
| 300m+ | Billboard/simplified | 1 Hz (health only) |

#### Collision Optimization

- **Near pieces (<20m):** Full collision detection
- **Mid pieces (20-100m):** Simplified collision boxes
- **Far pieces (>100m):** No collision (projectiles only)

#### Memory Management

- Max active pieces per match: 10,000
- Piece pooling: Reuse destroyed piece memory
- Cleanup interval: Every 30 seconds (remove far pieces)
- Final circle: Force cleanup of distant pieces

---

## BALANCE CONSIDERATIONS

### Mat Economy

**Target Mat Counts Throughout Match:**

| Game Phase | Lumenwood | Stoneweave | Starsteel |
|------------|-----------|------------|-----------|
| Drop (0-2 min) | 50-100 | 20-50 | 0-10 |
| Early Loot (2-5 min) | 150-250 | 75-150 | 10-30 |
| Mid Rotations (5-10 min) | 300-500 | 150-300 | 30-75 |
| Late Game (10-15 min) | 500-999 | 300-600 | 75-200 |
| Final Circles | 999 (cap) | 600-999 | 150-500 |

**Harvesting Rates:**
- Basic tool: 20 mats per 2.5s harvest cycle
- Upgraded tool: 30 mats per 2.5s cycle
- Team boost: +10% when near squad members

**Consumption Rates (Intense Build Fight):**
- 4-wall box + roof: 5 mats
- Ramp rush (10 ramps): 10 mats
- Edit-heavy fight: 15-20 mats per minute
- Sustained defense: 30-50 mats per minute

---

### Skill-Based Matchmaking Considerations

**Building Metrics for MMR:**
- Average pieces placed per match
- Edit success rate (% of successful edits)
- Build fight win rate
- Materials harvested per minute
- Structures destroyed per match

**Ranked Building Adjustments:**
- Higher ranks: Faster build speeds rewarded
- Lower ranks: More forgiving placement validation
- All ranks: Same material costs (no advantages)

---

## ACCESSIBILITY OPTIONS

### Building Assistance Toggles

**Beginner Mode:**
- Larger snap tolerance (20 units instead of 10)
- Extended ghost piece visibility (5s instead of instant fade)
- Audio cues for valid/invalid placements
- Auto-suggest optimal piece type
- Slower turbo build rate (easier control)

**Competitive Mode:**
- Standard snap tolerance
- Minimal UI during building
- Raw input (no buffering)
- Maximum turbo rate
- Manual piece selection only

**Custom Settings:**
- Toggle auto-pickup of dropped mats
- Colorblind-friendly ghost piece colors
- Reduced camera shake during destruction
- Audio visualizers for placement sounds
- One-button edit mode (simplifies edit workflow)

---

## CREATIVE MODE EXTENSIONS

### Additional Build Pieces (Creative Only)

**Decorative Pieces:**
- Fences and railings
- Windows with glass
- Doors that open/close
- Stairs (non-ramp, aesthetic)
- Pillars and columns
- Arches (decorative variant)

**Functional Devices:**
- Spawn pads
- Checkpoints
- Damage triggers
- Teleporters
- Timers and counters
- Score managers
- Bot spawners

**Terrain Tools:**
- Raise/lower terrain
- Paint biomes
- Place water volumes
- Add foliage
- Set lighting
- Configure weather

---

## TESTING CHECKLIST

### Functional Tests

- [ ] All 5 primary pieces place correctly
- [ ] All edit patterns work as intended
- [ ] Materials consume properly
- [ ] Health values match design
- [ ] Destruction works with all weapon types
- [ ] Turbo building rate-limited correctly
- [ ] Edit permissions work in squad mode
- [ ] Server validation prevents illegal placements
- [ ] Client correction smooth when server disagrees

### Feel Tests

- [ ] Ramp rush feels smooth and responsive
- [ ] Box defense can be completed in <1s
- [ ] Edit + shoot combo feels natural
- [ ] High ground retakes are viable
- [ ] No frustrating "almost worked" moments
- [ ] Beginner can complete basic structures
- [ ] Expert can execute advanced techniques

### Performance Tests

- [ ] 60 FPS with 500 active build pieces
- [ ] No hitching during mass destruction
- [ ] Network replication stable at 60 players
- [ ] Memory usage within budget
- [ ] Load times acceptable with full build history

### Exploit Prevention

- [ ] Cannot build inside players
- [ ] Cannot build through walls without LOS
- [ ] Cannot exceed max placement rate
- [ ] Cannot build in excluded zones
- [ ] Cannot edit enemy pieces in solo
- [ ] SI abuse prevented (if enabled)
- [ ] No infinite mat glitches

---

*This document will be updated based on playtesting feedback. All values are starting points subject to tuning.*
