# RealisticRoyale

An ultra-realistic Battle Royale game built with Unreal Engine 5, featuring original weapons, a unique map, and Fortnite-style building mechanics.

## Features

- **Ultra-Realistic Graphics**: Powered by UE5's Lumen Global Illumination and Nanite geometry
- **Original Weapons**: Modular weapon system ready for custom firearms
- **Building System**: Fortnite-inspired construction mechanics with grid snapping
- **Battle Royale Mode**: Shrinking safe zone, player elimination, and win conditions
- **Advanced Movement**: Sprinting, crouching, jumping, and smooth locomotion

## Project Structure

```
RealisticRoyale/
├── Config/
│   ├── DefaultEngine.ini    # Graphics and engine settings (Lumen, Nanite enabled)
│   └── DefaultGame.ini      # Project configuration
├── Source/
│   └── RealisticRoyale/
│       ├── RealisticRoyale.Build.cs
│       ├── RealisticRoyale.h
│       ├── RealisticRoyale.cpp
│       ├── RealisticRoyaleCharacter.h
│       ├── RealisticRoyaleCharacter.cpp
│       ├── WeaponBase.h
│       ├── WeaponBase.cpp
│       ├── RealisticRoyaleGameMode.h
│       └── RealisticRoyaleGameMode.cpp
└── README.md
```

## Prerequisites

1. **Unreal Engine 5.8+** (Download via Epic Games Launcher)
2. **Visual Studio 2022** with "Game Development with C++" workload
3. **16GB RAM minimum** (32GB recommended for ultra-realistic assets)
4. **DirectX 12 compatible GPU**
5. **100GB free SSD space**

## Installation Instructions

### Step 1: Create UE5 Project
1. Open Epic Games Launcher
2. Launch Unreal Engine 5.8 or newer
3. Click "Games" > "Third Person" template
4. Select "C++" project type (NOT Blueprint)
5. Name it "RealisticRoyale"
6. Enable "Starter Content"
7. Set Quality Preset to "Maximum"
8. Create project

### Step 2: Integrate Core Code
1. Close the Unreal Editor
2. Navigate to your project folder: `YourProjects/RealisticRoyale/`
3. Copy all files from this repository's `Source/RealisticRoyale/` folder into your project's `Source/RealisticRoyale/` folder
4. Replace the contents of `Config/DefaultEngine.ini` and `Config/DefaultGame.ini` with the versions from this repo
5. **Important for UE 5.8**: Ensure Enhanced Input plugin is enabled in Plugins menu

### Step 3: Generate Visual Studio Solution
1. Right-click on `RealisticRoyale.uproject` in your project folder
2. Select "Generate Visual Studio project files"
3. Wait for the process to complete (UE 5.8 may take slightly longer)

### Step 4: Compile in Visual Studio
1. Open `RealisticRoyale.sln` in Visual Studio 2022
2. Set build configuration to "Development Editor" and "Win64"
3. Build > Build Solution (Ctrl+Shift+B)
4. Wait for compilation (may take 5-15 minutes on first build with UE 5.8)

### Step 5: Configure Input (In Editor)
1. Launch the project by opening `RealisticRoyale.uproject`
2. Go to Edit > Project Settings > Input
3. Create Input Mapping Contexts for:
   - `IMC_Default` (Movement, Look, Jump, Sprint, Crouch)
   - `IMC_BuildMode` (Place Building, Rotate Building, Toggle Build Mode)
   - `IMC_Combat` (Fire, Reload, Switch Weapon)
4. Bind actions to keys (WASD, Space, Shift, Ctrl, E, R, F, etc.)

### Step 6: Set Up Game Mode
1. Open World Settings (Window > World Settings)
2. Set GameMode Override to `RealisticRoyaleGameMode`
3. Adjust Battle Royale parameters:
   - Initial Safe Zone Radius: 100000 (1km)
   - Shrink Speed: 50 cm/s
   - Damage Outside Zone: 5 HP/s

## Creating Original Weapons

To create new weapons, inherit from `AWeaponBase`:

```cpp
// Example: Heavy Shotgun
UCLASS()
class REALISTicroyale_API AHeavyShotgun : public AWeaponBase
{
    GENERATED_BODY()
    
    AHeavyShotgun()
    {
        Damage = 120.0f;
        FireRate = 1.0f;
        MagazineSize = 8;
        bIsAutomatic = false;
        Range = 3000.0f;
        // Assign custom mesh, sounds, particles
    }
};
```

## Map Design Guidelines

For an original, ultra-realistic map:

1. **Theme**: Fractured Archipelago or Post-Apocalyptic Metropolis
2. **Assets**: Use Quixel Megascans (free with UE5)
   - Search for: cliffs, ruins, modern buildings, vegetation
3. **Lighting**: 
   - Enable Lumen in World Settings
   - Add Sky Atmosphere and Exponential Height Fog
4. **POIs (Points of Interest)**:
   - Create 15-20 named locations
   - Mix verticality (tall buildings, caves, bridges)
   - Ensure loot distribution balance

## Performance Optimization for 16GB RAM (UE 5.8)

The project is configured for high fidelity with UE 5.8 optimizations, but if you experience issues:

1. The `DefaultEngine.ini` already includes UE 5.8-specific memory management settings
2. Reduce `r.ScreenPercentage` to 75 in `DefaultEngine.ini` if needed
3. Lower `r.TexturePoolSize` to 8000 for extreme cases
4. Disable Motion Blur temporarily during development
5. Use LODs (Level of Detail) for complex meshes
6. Stream levels instead of loading entire map at once
7. **UE 5.8 Tip**: Use the new "Memory Insights" tool in Unreal Insights to monitor RAM usage

## Next Steps for Development

- [ ] Implement full building grid system with snap points
- [ ] Add resource gathering (wood, stone, metal)
- [ ] Create 10+ original weapon blueprints
- [ ] Design complete map with 20+ POIs
- [ ] Add inventory UI and HUD
- [ ] Implement networking for multiplayer
- [ ] Add AI bots for testing
- [ ] Create lobby and matchmaking system
- [ ] Add vehicle system
- [ ] Implement sound design and music

## Legal Notice

This project is an original creation inspired by battle royale mechanics. All code, weapon designs, and map concepts are unique and do not infringe on any existing intellectual property. Do not use Fortnite trademarks, character models, or copyrighted assets.

## License

Copyright 2024 RealisticRoyale. All Rights Reserved.
This codebase is provided for educational and development purposes.

---

**Ready to build the next generation of Battle Royale games!** 🎮
