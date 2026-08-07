# Veyra: Shattered Skies

An original third-person battle royale game built in Unreal Engine 5.8 featuring fast-paced combat, grid-based building, and creative map-making.

## Project Overview

- **Engine:** Unreal Engine 5.8
- **Genre:** Battle Royale with Building & Creative Mode
- **Target Platforms:** PC (Primary), Console-ready
- **Player Count:** 60 players per match
- **Match Duration:** 15-20 minutes

## Core Features

- **Shatter Royale:** Classic build battle royale (Ranked & Unranked)
- **Barefront:** No-build variant focused on gunplay and positioning
- **Team Surge:** Team respawn mode
- **Collapse Skirmish:** Small-zone fast matches
- **Maker Realms:** Creative map-making with publishing
- **Training Grounds:** Practice mode with bots

## Quick Start

### Prerequisites

- Unreal Engine 5.8 installed via Epic Games Launcher
- Visual Studio 2022 with C++ game development workload (for PC)
- Git installed for version control

### Setup Instructions

1. Clone this repository
2. Open `VeyraShatteredSkies.uproject` in Unreal Engine 5.8
3. Let engine rebuild project files if prompted
4. Open the project and begin development

### Repository Structure

```
/workspace
├── Docs/              # Design documents, legal checklists, GDD, TDD
├── Source/            # C++ source code
├── Content/           # Unreal Engine content assets
├── Assets_Source/     # Source files for imported assets (AI prompts, etc.)
├── BuildScripts/      # Build and packaging scripts
├── Tests/             # Automated tests and test data
├── PROJECT_CHARTER.md # Project vision and pillars
└── README.md          # This file
```

## Branching Strategy

- `main` - Production-ready code
- `develop` - Integration branch for features
- `feature/*` - Feature branches (e.g., `feature/building-system`)
- `bugfix/*` - Bug fix branches
- `release/*` - Release preparation branches

## Key Documentation

- [Project Charter](./PROJECT_CHARTER.md) - Vision, pillars, and constraints
- [Initial Task Packet](./INITIAL_TASK_PACKET.json) - First milestone tasks

## Legal & Compliance

This project maintains strict originality standards:
- All content is original or properly licensed
- No Fortnite copyrighted content is used
- Asset provenance is tracked for all generated content
- UGC moderation pipeline is implemented for Creative mode

See `/Docs/Legal_Compliance_Checklist.md` for details.

## Development Phases

| Phase | Name | Target Week | Status |
|-------|------|-------------|--------|
| 0 | Initialization | 1 | In Progress |
| 1 | Concept Lock | 2 | Pending |
| 2 | Pre-Production | 4 | Pending |
| 3 | Prototype | 8 | Pending |
| 4 | Vertical Slice | 14 | Pending |
| 5 | Production | 20+ | Pending |
| 6 | Launch Readiness | TBD | Pending |

## Contact

For questions about this project, contact the human Game Director or Producer.

---

© 2024 Veyra Studios. All rights reserved. "Veyra: Shattered Skies" is an original IP.
