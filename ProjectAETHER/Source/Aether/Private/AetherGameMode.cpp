// Copyright 2024 Project AETHER. All Rights Reserved.

#include "AetherGameMode.h"
#include "GameFramework/GameStateBase.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"

AAetherGameMode::AAetherGameMode()
{
	// Battle Royale settings
	InitialSafeZoneRadius = 5000.0f; // 5km initial zone
	SafeZoneShrinkSpeed = 10.0f; // Units per second
	DamageOutsideZone = 5.0f; // Damage per second outside zone
	
	PlayersRemaining = 0;
	TotalPlayers = 100; // Standard BR player count
	
	CurrentSafeZoneRadius = InitialSafeZoneRadius;
	bZoneIsShrinking = false;
	TimeUntilNextShrink = 60.0f; // Start shrinking after 60 seconds

	// Set safe zone center to world origin (can be randomized in production)
	SafeZoneCenter = FVector(0.0f, 0.0f, 0.0f);

	// Tick every second for zone updates
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 1.0f;
}

void AAetherGameMode::BeginPlay()
{
	Super::BeginPlay();

	// Initialize player count from actual players
	AGameStateBase* GameState = GetGameState<AGameStateBase>();
	if (GameState)
	{
		TotalPlayers = GameState->PlayerArray.Num();
		PlayersRemaining = TotalPlayers;
	}

	// Start the match countdown
	FTimerHandle StartTimerHandle;
	GetWorldTimerManager().SetTimer(StartTimerHandle, this, &AAetherGameMode::StartMatch, 5.0f, false);
}

void AAetherGameMode::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	// Handle zone shrinking logic
	if (bZoneIsShrinking)
	{
		CurrentSafeZoneRadius -= SafeZoneShrinkSpeed * DeltaTime;
		
		if (CurrentSafeZoneRadius <= 0.0f)
		{
			CurrentSafeZoneRadius = 0.0f;
			bZoneIsShrinking = false;
			
			// Start next phase after delay
			TimeUntilNextShrink = 30.0f;
		}
		
		UpdateZoneDamage();
	}
	else if (CurrentSafeZoneRadius > 0.0f)
	{
		TimeUntilNextShrink -= DeltaTime;
		
		if (TimeUntilNextShrink <= 0.0f)
		{
			bZoneIsShrinking = true;
			// Could announce zone shrink to all players here
		}
	}
}

void AAetherGameMode::StartMatch()
{
	// Begin the actual match
	// All players are now eligible for elimination
}

void AAetherGameMode::ShrinkZone()
{
	bZoneIsShrinking = true;
}

float AAetherGameMode::GetDistanceFromSafeZone(FVector Location)
{
	float DistanceToCenter = FVector::DistXY(Location, SafeZoneCenter);
	return FMath::Max(0.0f, DistanceToCenter - CurrentSafeZoneRadius);
}

bool AAetherGameMode::IsInSafeZone(FVector Location)
{
	float DistanceToCenter = FVector::DistXY(Location, SafeZoneCenter);
	return DistanceToCenter <= CurrentSafeZoneRadius;
}

void AAetherGameMode::PlayerEliminated(AController* EliminatedController, AController* EliminatorController)
{
	PlayersRemaining--;

	// Check for win condition
	if (PlayersRemaining <= 1)
	{
		// Game over - someone won!
		if (EliminatorController)
		{
			// Eliminator wins
		}
		else if (EliminatedController)
		{
			// Last person died to zone - no winner or previous person wins
		}
		
		EndGame(EliminatorController);
	}
}

void AAetherGameMode::UpdateZoneDamage()
{
	// Apply damage to all players outside the zone
	for (FConstPlayerControllerIterator Iterator = GetWorld()->GetPlayerControllerIterator(); Iterator; ++Iterator)
	{
		AController* Controller = Iterator->Get();
		if (Controller && Controller->GetPawn())
		{
			FVector PawnLocation = Controller->GetPawn()->GetActorLocation();
			
			if (!IsInSafeZone(PawnLocation))
			{
				// Apply damage over time
				UGameplayStatics::ApplyDamage(Controller->GetPawn(), DamageOutsideZone, Controller, nullptr, UDamageType::StaticClass());
				
				// Could notify player they're taking zone damage
			}
		}
	}
}

void AAetherGameMode::EndGame(AController* Winner)
{
	// End the game and declare winner
	// In production, this would handle scoring, rewards, return to lobby, etc.
}
