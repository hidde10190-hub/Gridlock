# Project AETHER

**Ultra-Realistic Battle Royale Game Built on Unreal Engine 5**

## Overview

Project AETHER is an original battle royale game featuring:
- **Ultra-realistic graphics** using UE5's Lumen and Nanite technologies
- **Fortnite-style building mechanics** with walls, floors, stairs, and roofs
- **Original weapon system** including unique weapons like Energy Rifles and Gravity Launchers
- **Dynamic shrinking safe zone** battle royale gameplay
- **Original map design** (fractured archipelago theme)

## Prerequisites

- **Unreal Engine 5.3+** (Download from Epic Games Launcher)
- **Visual Studio 2022** with C++ Game Development workload
- **Git** for version control

## Installation

### Step 1: Clone or Download
```bash
git clone https://github.com/yourusername/ProjectAETHER.git
cd ProjectAETHER
```

### Step 2: Generate Visual Studio Project
1. Right-click on `ProjectAETHER.uproject`
2. Select "Generate Visual Studio project files"
3. Wait for the process to complete

### Step 3: Open in Visual Studio
1. Open `ProjectAETHER.sln` in Visual Studio 2022
2. Set configuration to "Development Editor"
3. Set platform to "Win64"
4. Build the solution (Ctrl+Shift+B)

### Step 4: Open in Unreal Engine
1. Right-click `ProjectAETHER.uproject`
2. Select "Open with Unreal Engine"
3. Wait for shaders to compile

## Project Structure

```
ProjectAETHER/
├── Config/
│   ├── DefaultEngine.ini      # Engine settings (Lumen, Nanite enabled)
│   └── DefaultGame.ini        # Game settings and balance values
├── Content/                    # Assets (maps, meshes, materials)
└── Source/
    └── Aether/
        ├── Public/
        │   ├── Aether.h
        │   ├── AetherCharacter.h    # Player character class
        │   ├── AetherGameMode.h     # Battle royale game mode
        │   ├── BuildingPiece.h      # Building system
        │   ├── WeaponBase.h         # Weapon base class
        │   └── AetherModule.h
        ├── Private/
        │   ├── Aether.cpp
        │   ├── AetherCharacter.cpp
        │   ├── AetherGameMode.cpp
        │   ├── BuildingPiece.cpp
        │   ├── WeaponBase.cpp
        │   └── AetherModule.cpp
        └── Aether.Build.cs
```

## Core Features

### 1. Character System (`AetherCharacter`)
- Realistic movement physics (sprint, crouch, jump)
- First-person/Third-person camera with lag
- Health system (100 HP)
- Building mode toggle
- Weapon handling

**Controls:**
- WASD: Movement
- Shift: Sprint
- Ctrl: Crouch
- Space: Jump
- Mouse: Look/Aim
- Left Click: Fire
- Right Click: Aim Down Sights
- R: Reload
- Tab: Switch Weapon
- B: Enter/Exit Building Mode
- Q: Rotate Building Piece
- Left Click (Build Mode): Place Building
- 1-4: Select Building Type (Wall/Floor/Stair/Roof)
- E: Interact

### 2. Weapon System (`WeaponBase`)
Original weapon types:
- **Assault Rifle**: Balanced automatic weapon
- **Sniper Rifle**: High damage, long range
- **Shotgun**: Close quarters devastation
- **SMG**: High fire rate
- **Energy Rifle** (Original): Continuous energy beam
- **Gravity Launcher** (Original): Fires gravity wells that pull enemies

Weapon features:
- Damage falloff over distance
- Accuracy spread (reduced when aiming)
- Magazine and reserve ammo system
- Automatic and semi-auto fire modes
- Reload timers

### 3. Building System (`BuildingPiece`)
Four building types:
- **Wall**: Vertical defensive barrier
- **Floor**: Horizontal platform
- **Stair**: Inclined ramp for vertical movement
- **Roof**: Sloped roof piece

Features:
- Grid-based placement (planned)
- Preview before placement
- Health system (500 HP per piece)
- Resource cost system (planned)
- Rotation support

### 4. Battle Royale Mode (`AetherGameMode`)
- 100-player matches (configurable)
- Shrinking safe zone (5km initial radius)
- Zone damage over time (5 DPS)
- Elimination tracking
- Win condition detection

## Graphics Settings

The project is configured for ultra-realistic visuals:

- **Lumen**: Real-time global illumination
- **Nanite**: Virtualized geometry for high-poly assets
- **Virtual Textures**: Streaming high-res textures
- **Ray Traced Reflections**: Optional (requires RTX)
- **Temporal AA**: High-quality anti-aliasing
- **Screen Space AO**: Ambient occlusion
- **Bloom**: HDR bloom effect
- **Auto Exposure**: Eye adaptation

## Next Steps for Development

### Immediate Tasks
1. **Create Input Actions**: In UE5 Editor, create Input Mapping Contexts for Enhanced Input
2. **Add Mesh Assets**: Import or create meshes for:
   - Character model
   - Weapons (all types)
   - Building pieces (wall, floor, stair, roof)
3. **Create Test Map**: Build a simple terrain for testing
4. **Setup Materials**: Create realistic materials using Quixel Megascans

### Short-term Goals
1. Implement grid-snapping for building
2. Add resource gathering system
3. Create loot spawning system
4. Add inventory UI
5. Implement networking replication for multiplayer

### Long-term Vision
1. Original fractured archipelago map
2. 10+ unique weapons
3. Vehicle system
4. AI bots for filling matches
5. Ranked matchmaking
6. Custom game modes

## Legal Notice

This is an **original game** inspired by the battle royale genre. All code, weapon designs, and map concepts are original creations. This project does not use any copyrighted assets from Fortnite or Epic Games beyond the Unreal Engine framework.

## License

Copyright 2024 Project AETHER. All Rights Reserved.

This code is provided for educational purposes. Commercial use requires explicit permission.

## Support

For issues, questions, or contributions:
- GitHub Issues: [Link to your repo]
- Discord: [Link to your server]
- Email: support@aetherstudios.com

---

**Built with ❤️ using Unreal Engine 5**
