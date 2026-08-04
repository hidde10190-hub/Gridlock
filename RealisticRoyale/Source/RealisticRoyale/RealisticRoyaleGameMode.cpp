// Copyright Epic Games, Inc. All Rights Reserved.

#include "RealisticRoyaleGameMode.h"
#include "RealisticRoyaleCharacter.h"
#include "UObject/ConstructorHelpers.h"

ARealisticRoyaleGameMode::ARealisticRoyaleGameMode()
{
	// Set default pawn class to our Character
	static ConstructorHelpers::FClassFinder<APawn> PlayerPawnBPClass(TEXT("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"));
	if (PlayerPawnBPClass.Class != NULL)
	{
		DefaultPawnClass = PlayerPawnBPClass.Class;
	}

	SafeZoneRadius = 10000.0f; // 10km start
	ShrinkRate = 1.0f; // 1 unit per second
	bZoneShrinking = false;
	CurrentTime = 0.0f;
}

void ARealisticRoyaleGameMode::StartMatch()
{
	Super::StartMatch();
	
	// Start shrinking after 30 seconds
	FTimerHandle TimerHandle;
	GetWorldTimerManager().SetTimer(TimerHandle, this, &ARealisticRoyaleGameMode::StartShrinking, 30.0f, false);
}

void ARealisticRoyaleGameMode::StartShrinking()
{
	bZoneShrinking = true;
	// In a real game, you would notify players here via HUD
}

void ARealisticRoyaleGameMode::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (bZoneShrinking && SafeZoneRadius > 0.0f)
	{
		SafeZoneRadius -= ShrinkRate * DeltaSeconds;
		if (SafeZoneRadius < 0.0f) SafeZoneRadius = 0.0f;
		
		// TODO: Check player distances from center and apply damage if outside SafeZoneRadius
	}
}