# Realistic Royale - UE5.8 Prototype

An ultra-realistic Battle Royale prototype built on Unreal Engine 5.8.

## Features
- **Movement**: Sprint, Crouch, Smooth Camera
- **Building**: Toggle build mode, rotate structures (logic ready)
- **Weapons**: Modular system ready for original weapons
- **Battle Royale**: Shrinking safe zone logic
- **Graphics**: Configured for Lumen, Nanite, Virtual Shadows

## Prerequisites
- Unreal Engine 5.8
- Visual Studio 2022 (with C++ Game Dev workload)
- 16GB+ RAM (Recommended 32GB for high-res assets)

## Installation
1. Copy this folder to your `Unreal Projects` directory.
2. Right-click `RealisticRoyale.uproject` -> "Generate Visual Studio project files".
3. Open `RealisticRoyale.sln` in Visual Studio.
4. Build Solution (Ctrl+Shift+B).
5. Launch by double-clicking `RealisticRoyale.uproject`.

## Controls (Configure in Editor)
- WASD: Move
- Shift: Sprint
- Space: Jump
- Ctrl: Crouch
- B: Toggle Build Mode
- R: Rotate Building
- Left Click: Fire / Place
- Mouse: Look

## Next Steps
1. Configure Input Mappings in Project Settings.
2. Create Blueprint classes extending `WeaponBase`.
3. Design your original map using Quixel Megascans.
