# UE5.8 Project Implementation Guide - Veyra: Shattered Skies

## PROJECT SETUP STATUS

**Project Name:** ProjectAETHER (Internal) / Veyra: Shattered Skies (Public)  
**Engine Version:** Unreal Engine 5.8  
**Repository:** `/workspace/`  
**Status:** Phase 0 Complete - Ready for Production

---

## DIRECTORY STRUCTURE

```
/workspace/
├── .gitignore                      # UE5.8 optimized gitignore
├── README.md                       # Project overview & setup
├── PROJECT_CHARTER.md              # Core pillars & vision
├── INITIAL_TASK_PACKET.json        # First milestone tasks
│
├── Docs/
│   ├── Legal_Compliance_Checklist.md
│   ├── Asset_Provenance_Template.csv
│   ├── Map_Design_Document.md          # COMPLETE - 12 POIs, 8 biomes
│   ├── Character_Skin_System_Design.md # COMPLETE - Full skin system
│   ├── Building_System_Design.md       # COMPLETE - Grid-based building
│   └── [Future: Weapon_Design_Doc.md]
│
├── ProjectAETHER/                  # Main UE5.8 Project Folder
│   ├── ProjectAETHER.uproject      # UE5.8 project file
│   ├── Config/                     # Engine & game configuration
│   ├── Source/                     # C++ source code
│   │   └── ProjectAETHER/
│   │       ├── ProjectAETHER.Build.cs
│   │       ├── ProjectAETHER.h
│   │       ├── ProjectAETHERGameModeBase.h/.cpp
│   │       └── [Future: Game systems]
│   │
│   └── Content/                    # All game assets (Blueprints, meshes, etc.)
│       ├── Maps/                   # Level files (.umap)
│       ├── Blueprints/
│       │   ├── Characters/         # Player, AI, bot BPs
│       │   ├── Weapons/            # Weapon BPs
│       │   ├── Building/           # Build piece BPs
│       │   ├── GameModes/          # Mode logic BPs
│       │   ├── AI/                 # Bot behavior BPs
│       │   ├── UI/                 # Widget BPs
│       │   └── VFX/                # Niagara systems
│       │
│       ├── Meshes/
│       │   ├── Characters/         # 3D models for skins
│       │   ├── Weapons/            # Weapon models
│       │   ├── Environment/        # Map geometry
│       │   └── Props/              # Decorative items
│       │
│       ├── Materials/              # Material assets
│       ├── Textures/               # Texture files
│       ├── Sounds/
│       │   ├── Weapons/            # Weapon SFX
│       │   ├── UI/                 # Menu sounds
│       │   ├── Music/              # Background tracks
│       │   └── Voice/              # VO lines
│       │
│       ├── DataTables/             # Game balance data
│       └── Input/                  # Enhanced Input assets
│
├── Assets_Source/                  # Source files for asset generation
│   ├── Characters/                 # AI prompts, reference sheets
│   ├── Weapons/                    # Concept art briefs
│   ├── Environment/                # Biome reference packs
│   └── Audio/                      # Music/sound briefs
│
├── BuildScripts/                   # Automation scripts
│   ├── BuildGame.bat               # Windows build script
│   ├── BuildGame.sh                # Linux/Mac build script
│   └── PackageRelease.ps1          # Release packaging
│
└── Tests/
    ├── Functional/                 # Automated functional tests
    ├── Performance/                # FPS/memory benchmarks
    └── Network/                    # Replication tests
```

---

## CORE SYSTEMS TO IMPLEMENT

### Priority 1: Foundation (Weeks 1-4)

#### 1.1 Player Character System
**Location:** `Content/Blueprints/Characters/BP_VeyraCharacter.uasset`

**Components:**
- Character movement component (sprint, jump, crouch, slide)
- Camera boom (third-person follow)
- Spring arm (collision-aware)
- Mesh component (skeletal mesh socket)
- Ability system component (GAS integration)
- Input mapping context (Enhanced Input)

**C++ Base Class:** `AVeyraCharacter`
```cpp
// Key properties to replicate:
- CurrentHealth (float, replicated)
- CurrentShield (float, replicated)
- InventoryComponent (replicated struct)
- bIsAiming (bool, replicated)
- CurrentWeapon (reference, replicated)
```

---

#### 1.2 Third-Person Controller
**Location:** `Content/Blueprints/Characters/BP_VeyraPlayerController.uasset`

**Features:**
- Mouse look sensitivity settings
- Aim down sights (ADS) toggle/hold
- Sprint toggle/hold
- Jump hold for variable height
- Crouch/prone transitions
- Slide mechanic (optional, based on playtesting)

**Input Actions:**
```
IA_MoveForward (Axis)
IA_MoveRight (Axis)
IA_LookUp (Axis)
IA_Turn (Axis)
IA_Jump (Action)
IA_Sprint (Action)
IA_Aim (Action)
IA_Fire (Action)
IA_Reload (Action)
IA_Interact (Action)
IA_BuildMode (Action)
```

---

#### 1.3 Basic Weapon Framework
**Location:** `Content/Blueprints/Weapons/BP_WeaponBase.uasset`

**Base Properties:**
- Damage per shot
- Fire rate (RPM)
- Magazine size
- Reload time
- Spread pattern
- Recoil values (vertical/horizontal)
- Range falloff
- Ammo type

**Weapon Classes to Create:**
1. BP_PulsePeacemaker (Energy Pistol)
2. BP_ShardStitcher (SMG)
3. BP_PrismCarbine (Assault Rifle)
4. BP_EchoBreaker (Shotgun)
5. BP_LongspineDMR (Marksman Rifle)
6. BP_VeilPiercer (Sniper Rifle)

---

#### 1.4 Inventory System
**Location:** `Content/Blueprints/Characters/BP_InventoryComponent.uasset`

**Slots:**
- Weapon Slot 1 (Primary)
- Weapon Slot 2 (Secondary)
- Weapon Slot 3 (Tertiary)
- Consumable Slot 1-4
- Resource Slot (Lumenwood/Stoneweave/Starsteel)

**Functions:**
- AddItem(ItemData)
- RemoveItem(ItemId)
- SwapItems(SlotA, SlotB)
- GetBestWeaponForRange(Distance)
- HasAmmo(WeaponClass)
- ConsumeResource(MaterialType, Amount)

---

### Priority 2: Building System (Weeks 3-6)

#### 2.1 Build Piece Base Class
**Location:** `Content/Blueprints/Building/BP_BuildPieceBase.uasset`

**C++ Class:** `ABuildPiece`
```cpp
UCLASS()
class ABuildPiece : public AActor
{
    GENERATED_BODY()
    
    UPROPERTY(VisibleAnywhere)
    UStaticMeshComponent* MeshComponent;
    
    UPROPERTY(ReplicatedUsing=OnRep_Health)
    int32 Health;
    
    UPROPERTY()
    EBuildMaterial MaterialType;
    
    UPROPERTY()
    FGuid OwnerId;
    
    UFUNCTION()
    void OnRep_Health();
    
    UFUNCTION(Server, Reliable)
    void ServerRequestEdit(FEditPattern Pattern);
};
```

---

#### 2.2 Building Manager Component
**Location:** `Content/Blueprints/Building/BP_BuildingManager.uasset`

**Responsibilities:**
- Track player's material counts
- Validate placement requests
- Handle grid snapping calculations
- Manage build history (for editing)
- Communicate with server for authority checks

**Key Functions:**
```
CanBuild(PieceType, MaterialType) → bool
GetSnapLocation(StartTrace, EndTrace) → FVector, FRotator
ServerPlacePiece(PieceData)
ClientPredictPlacement(GhostPiece)
EditPiece(PieceId, NewPattern)
```

---

#### 2.3 Edit Mode System
**Location:** `Content/Blueprints/Building/BP_EditManager.uasset`

**Flow:**
1. Player aims at own piece → Highlight editable pieces
2. Press Edit → Show pattern grid overlay
3. Select pattern sections → Preview result
4. Confirm → Send edit RPC → Apply new mesh

**Edit Patterns Data Table:** `DT_EditPatterns`
| PatternID | PieceType | SectionsToRemove | NewCollision |
|-----------|-----------|------------------|--------------|
| Doorway   | Wall      | [CenterBottom]   | FrameOnly    |
| Window    | Wall      | [CenterTop]      | FrameOnly    |
| TrapDoor  | Floor     | [Center]         | EdgeOnly     |

---

### Priority 3: Map Implementation (Weeks 4-10)

#### 3.1 Main Battle Royale Map
**Location:** `Content/Maps/MAP_SunderedMeridian.umap`

**World Partition Settings:**
- Cell Size: 512m x 512m
- Total Cells: ~64 (8x8 grid for 4km x 4km)
- Loading Distance: Based on player speed + render distance

**POI Implementation Order:**
1. Meridian Core (Central landmark - first for testing)
2. The Clockspire (Vertical test case)
3. Leviathan Docks (Water combat test)
4. Remaining 9 major POIs
5. Minor POIs and landmarks

---

#### 3.2 Landscape Setup
**Tool:** UE5.8 Landscape System with World Partition

**Layers:**
- BaseTerrain (heightmap)
- BiomeMask (weight-blended materials)
- FoliageLayer (grass, trees, mushrooms)
- DecalLayer (wear, damage, detail)

**Biome Materials:**
- M_PrismDunes (glassy sand with crystal inclusions)
- M_BrassfallJungle (metallic vegetation)
- M_HollowTides (shallow water over ruins)
- M_AuroraTundra (ice with subsurface scattering)
- M_MyceliumReach (organic fungal surfaces)
- M_SkyharborGraveyard (floating rock platforms)
- M_ObsidianSteppes (volcanic glass)
- M_CinderLagoon (tropical volcanic mix)

---

#### 3.3 POI Blueprint System
**Location:** `Content/Blueprints/Environment/BP_POIBase.uasset`

**Features:**
- Define loot spawn points array
- Set rarity weights per POI
- Configure environmental hazards
- Mark navigation modifiers
- Set ambient sound zones

**Example: BP_Clockspire**
```
LootSpawns: [45 points]
- TopChamber: Mythforged guaranteed
- GearPlatforms: Radiant 30%, Awakened 70%
- LowerLevels: Tempered 60%, Awakened 40%

Hazards: [RotatingGears, TimeDilationZones, BellStun]
NavModifiers: [VerticalPaths, LimitedCover]
AmbientSound: S_ClockspireAmbience (ticking, gears)
```

---

### Priority 4: AI/Bot System (Weeks 5-8)

#### 4.1 Bot Character BP
**Location:** `Content/Blueprints/AI/BP_BotCharacter.uasset`

**Inherits From:** BP_VeyraCharacter  
**Additional Components:**
- AIController reference
- Behavior Tree executor
- Blackboard for state tracking
- EQS query component

**Bot-Specific Properties:**
- SkillProfile (Rookie/Trooper/Veteran/Elite)
- ReactionDelay (configurable ms)
- AimError (degrees variance)
- DecisionNoise (randomness factor)
- bIsBot = true (replicated flag)

---

#### 4.2 Behavior Tree Structure
**Location:** `Content/Blueprints/AI/BT_BotMain.uasset`

**Root → Selector:**
1. **Zone Safety Check** (move if in damage)
2. **Combat Engagement** (if enemy visible)
   - Aim at enemy
   - Shoot if in range/accuracy
   - Take cover if health low
   - Build defense (if building enabled)
3. **Loot Acquisition** (if no enemies, low gear)
   - Navigate to best loot
   - Pick up item
   - Equip upgrade
4. **Rotation to Zone** (if far from safe area)
   - Calculate optimal path
   - Use mobility tools
5. **Idle Patrol** (default)
   - Move to random point
   - Scan for threats

---

#### 4.3 Bot Spawning System
**Location:** `Content/Blueprints/GameModes/BP_BotSpawner.uasset`

**Integration with Matchmaking:**
- Receives bot count from lobby service
- Spawns bots with appropriate skill distribution
- Assigns original names from name table
- Sets bot loadouts based on mode rules

**Bot Name Table:** `DT_BotNames`
| BotID | FirstName | LastName | Title (optional) |
|-------|-----------|----------|------------------|
| 001   | Kael      | Voidborn | the Seeker       |
| 002   | Lyra      | Sunforge | the Brave        |
| ...   | ...       | ...      | ...              |

Total Names Needed: 100+ unique combinations

---

### Priority 5: Game Modes (Weeks 6-10)

#### 5.1 Battle Royale Game Mode
**Location:** `Content/Blueprints/GameModes/BP_ShatterRoyaleGM.uasset`

**Phases:**
1. **PreMatch** (Lobby wait, 30s)
2. **Deployment** (Drop phase, 60s)
3. **Warmup** (First zone forms, 120s)
4. **MidGame** (Zones 2-5, ~600s)
5. **EndGame** (Zones 6-8, ~180s)
6. **MatchEnd** (Results screen)

**State Machine:**
```
ELobby → EDropping → ELive → EEnding
   ↓          ↓          ↓         ↓
Wait     Freefall   Combat    Rewards
```

---

#### 5.2 Zone Manager Component
**Location:** `Content/Blueprints/GameModes/BP_ZoneManager.uasset`

**Properties:**
- CurrentPhase (1-8)
- ZoneCenter (FVector, replicated)
- ZoneRadius (float, replicated)
- NextZoneCenter (FVector)
- TimeUntilShrink (float)
- DamagePerSecond (float)

**Timeline:** Curve-based radius reduction per phase

---

#### 5.3 No-Build Mode Variant
**Location:** `Content/Blueprints/GameModes/BP_BarefrontGM.uasset`

**Changes from Standard:**
- Building disabled (or severely limited mats)
- Increased movement speed (+10%)
- More cover in map design
- Different weapon balance (shotguns stronger)
- Shorter match target (12-15 min)

---

#### 5.4 Team Respawn Mode
**Location:** `Content/Blueprints/GameModes/BP_TeamSurgeGM.uasset`

**Rules:**
- 2 Teams (24v24 or 32v32)
- Respawns enabled after 5s delay
- Score limit: 100 eliminations OR 10 min time limit
- Multiple capture points for bonus points
- Loadout selection before spawn

---

### Priority 6: Matchmaking & Lobby (Weeks 7-11)

#### 6.1 Queue Manager (Backend Service Abstraction)
**Location:** `Source/ProjectAETHER/Matchmaking/QueueManager.h`

**Interface:**
```cpp
class UQueueManager : public UGameInstanceSubsystem
{
    void JoinQueue(EQueueType Type, FPartyInfo Party);
    void LeaveQueue();
    void OnMatchFound(FMatchInfo Match);
    void OnBotFillTriggered(int32 BotCount);
    
    // Timer management
    float GetQueueTime();
    bool ShouldTriggerBotFill();
};
```

---

#### 6.2 Bot Fill Logic Implementation
**Location:** `Source/ProjectAETHER/Matchmaking/BotFillService.cpp`

**Exact Rules from Charter:**

```cpp
void BotFillService::CheckBotFillConditions()
{
    if (QueueType == EQueueType::Unranked)
    {
        if (HumanPlayersInQueue == 1 && QueueTimer >= 120.0f)
        {
            TriggerBotFill(TargetPlayers - HumanPlayersInQueue);
        }
    }
    else if (QueueType == EQueueType::Ranked)
    {
        if (HumanPlayersInQueue == 1 && QueueTimer >= 300.0f)
        {
            TriggerBotFill(TargetPlayers - HumanPlayersInQueue);
        }
    }
}
```

**Important Considerations:**
- Timer resets if additional humans join
- Humans always replace bots before launch
- Analytics track human vs bot counts separately
- Bot skill profiles match remaining slots

---

#### 6.3 Lobby State Management
**Location:** `Content/Blueprints/UI/BP_LobbyWidget.uasset`

**States:**
- WaitingForPlayers (showing queue timer)
- BotFillActive (filling with bots)
- MatchReady (countdown to launch)
- LaunchingMap (server travel)

**UI Elements:**
- Player list (human/bot indicators)
- Queue timer display
- Estimated time remaining
- Mode/map info
- Ready status

---

### Priority 7: UI/UX System (Weeks 8-12)

#### 7.1 Common UI Framework
**Location:** `Content/Blueprints/UI/`

**Widgets to Create:**
- WBP_MainMenu (mode selection, settings)
- WBP_LobbyScreen (party, queue)
- WBP_HUD_InGame (health, ammo, minimap, mats)
- WBP_BuildingUI (piece selector, material counter)
- WBP_InventoryScreen (loot management)
- WBP_SettingsMenu (video, audio, input, accessibility)
- WBP_ItemShop (cosmetics browser)
- WBP_BattlePass (progression track)
- WBP_EndOfMatch (results, stats)

---

#### 7.2 HUD Design Specifications
**Location:** `Docs/HUD_Design.pdf` (create concept art)

**Key Elements:**
- Health bar (bottom left, animated)
- Shield bar (above health, separate color)
- Ammo counter (bottom right, weapon-specific)
- Minimap (top right circular, shows zone)
- Material counts (bottom center, 3 icons)
- Elimination feed (top center, temporary)
- Zone timer (top center, persistent)
- Squad status (left side, portraits)

**Color Scheme:**
- Health: Bright cyan (#00FFFF)
- Shield: Vibrant purple (#9D00FF)
- Lumenwood: Amber gold (#FFBF00)
- Stoneweave: Slate blue (#6A5ACD)
- Starsteel: Silver-white (#E8E8E8)
- Zone: Warning orange (#FF6600)

---

### Priority 8: VFX & Audio (Weeks 9-12)

#### 8.1 Niagara Systems Library
**Location:** `Content/VFX/NS_*`

**Required Systems:**
- NS_Weapon_Impact_Crystal (Lumenwood hits)
- NS_Weapon_Impact_Stone (Stoneweave hits)
- NS_Weapon_Impact_Metal (Starsteel hits)
- NS_Build_Place (structure materialization)
- NS_Build_Destroy (hardlight shatter)
- NS_Zone_Barrier (shrinking wall effect)
- NS_Contrail_* (multiple skydive trails)
- NS_Healing (revive/heal effects)
- NS_Explosion_* (various explosive types)

---

#### 8.2 MetaSound Audio Architecture
**Location:** `Content/Sounds/`

**Sound Categories:**
- **Weapons:** Fire, reload, empty click, equip, drop
- **Building:** Place, edit, destroy, insufficient mats
- **Movement:** Footsteps (per surface), land, jump, swim
- **UI:** Click, confirm, back, error, notification
- **Music:** Lobby theme, match intro, tension builder, victory
- **Voice:** Announcer (zone warnings), operator barks

**Audio Priorities:**
1. Enemy footsteps (critical for competitive play)
2. Weapon fire (own and nearby)
3. Building sounds (combat awareness)
4. Zone audio cue (survival priority)
5. UI feedback (menus only)

---

## DATA TABLES REFERENCE

### DT_WeaponStats
All weapon balance values in one table for easy tuning.

| Column | Type | Description |
|--------|------|-------------|
| WeaponName | FName | Identifier |
| Damage | float | Base damage per shot |
| FireRate | float | Rounds per minute |
| MagazineSize | int32 | Shots before reload |
| ReloadTime | float | Seconds to reload |
| SpreadHip | float | Hip fire spread degrees |
| SpreadADS | float | Aimed spread degrees |
| RecoilVertical | float | Vertical recoil per shot |
| RecoilHorizontal | float | Horizontal variance |
| MaxRange | float | Falloff start distance |
| DamageFalloffEnd | float | Minimum damage distance |

---

### DT_BuildPieceStats
Balance for all building pieces.

| Column | Type | Description |
|--------|------|-------------|
| PieceType | EBuildPieceType | Wall/Floor/Ramp/etc |
| LumenwoodHealth | int32 | HP with crystal mats |
| StoneweaveHealth | int32 | HP with mineral mats |
| StarsteelHealth | int32 | HP with alloy mats |
| BuildTime | float | Seconds to place |
| CostMultiplier | float | Material cost modifier |

---

### DT_LootSpawns
Define what spawns where across the map.

| Column | Type | Description |
|--------|------|-------------|
| LocationTag | FName | POI identifier |
| WeaponWeights | TMap<FName,float> | Rarity distributions |
| ConsumableChance | float | % for healing/items |
| ResourceChance | float | % for mats |
| ChestCount | int32 | Guaranteed chests |
| GroundLootDensity | float | Items per square meter |

---

## NETWORK REPLICATION STRATEGY

### Replication Graph Configuration

**High Priority (always replicate to relevant clients):**
- Player locations and rotations
- Active weapon states
- Health/shield values
- Build piece placements/destructions
- Zone state (center, radius, phase)
- Elimination events

**Medium Priority (conditional replication):**
- Loot item pickups (only to nearby players)
- Building ghost previews (owner only)
- Emote activations (within 100m)
- Ambient VFX (within render distance)

**Low Priority (minimal replication):**
- Cosmetic variants (once at match start)
- Distant audio events
- Background music state
- Menu UI states

---

### Relevant Distance Thresholds

| Entity Type | RelevantDistance | IrrelevantDistance |
|-------------|------------------|-------------------|
| Players | 0m | 300m |
| Build Pieces | 0m | 200m |
| Loot Items | 0m | 50m |
| Projectiles | 0m | 150m |
| VFX | 0m | 100m |
| Audio | 0m | Variable by type |

---

## PERFORMANCE BUDGETS

### Target Specifications

**Platform:** Mid-range PC (GTX 1060 / RX 580, 16GB RAM)

| Metric | Target | Maximum |
|--------|--------|---------|
| FPS | 60 | 144+ (high-end) |
| Frame Time | 16.67ms | 33ms (30 FPS floor) |
| Draw Calls | < 2000 | 3000 |
| Triangle Count | < 5M | 10M |
| Memory Usage | < 8GB VRAM | 12GB |
| Network Bandwidth | < 50 KB/s | 100 KB/s |
| Server Tick Rate | 30 Hz | 60 Hz |

---

### Optimization Strategies

**LOD System:**
- All static meshes: 4 LOD levels
- Characters: 3 LOD levels
- Build pieces: 2 LOD levels (near/far)
- HLODs for POI clusters

**Occlusion Culling:**
- Pre-computed visibility cells
- Dynamic occlusion for buildings
- Aggressive culling for distant POIs

**Streaming:**
- World Partition cell streaming
- Virtual texturing for large surfaces
- Async loading during match

---

## TESTING PROTOCOLS

### Automated Testing Suite

**Functional Tests (`Tests/Functional/`):**
- Test_WeaponDamage
- Test_BuildPlacement
- Test_EditPermissions
- Test_ZoneDamage
- Test_LootSpawning
- Test_BotBehavior

**Performance Benchmarks (`Tests/Performance/`):**
- Benchmark_FPS_60Players
- Benchmark_MemoryUsage
- Benchmark_NetworkLoad
- Benchmark_LoadTimes

**Network Tests (`Tests/Network/`):**
- Test_ReplicationAccuracy
- Test_LagCompensation
- Test_ServerAuthority
- Test_BotFillLogic

---

### Playtest Schedule

**Week 4:** Internal team prototype review  
**Week 6:** Closed alpha (10 external testers)  
**Week 8:** Beta test (50 players, bot-filled matches)  
**Week 10:** Open beta (200 players, stress test)  
**Week 12:** Launch candidate (final polish)

---

## NEXT STEPS FOR HUMAN TEAM

1. **Review Design Documents:**
   - Map_Design_Document.md ✓ Complete
   - Character_Skin_System_Design.md ✓ Complete
   - Building_System_Design.md ✓ Complete
   
2. **Approve Asset Creation:**
   - Begin character model creation (3 base archetypes)
   - Start environment blockout (Meridian Core first)
   - Commission weapon concept art (13 weapons)

3. **Engineering Sprint Planning:**
   - Week 1-2: Character controller + basic shooting
   - Week 3-4: Building system prototype
   - Week 5-6: One complete POI + loot flow

4. **Legal Review:**
   - Trademark search for "Veyra", "Shattered Skies"
   - Review all weapon names for conflicts
   - Verify skin designs don't infringe existing IP

5. **Backend Setup:**
   - Choose matchmaking provider (PlayFab, AccelByte, custom)
   - Set up analytics pipeline
   - Configure CI/CD pipeline

---

*This guide will be updated as production progresses. Contact the orchestrator agent for task assignments.*
