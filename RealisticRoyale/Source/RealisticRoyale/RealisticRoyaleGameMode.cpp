// Copyright 2024 RealisticRoyale. All Rights Reserved.

#include "RealisticRoyaleGameMode.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMathLibrary.h"

ARealisticRoyaleGameMode::ARealisticRoyaleGameMode()
{
	// Battle Royale Defaults
	InitialSafeZoneRadius = 100000.0f; // 1km
	SafeZoneShrinkSpeed = 50.0f; // cm/s
	DamageOutsideZonePerSecond = 5.0f;
	TimeBeforeShrinkStart = 60.0f; // Start shrinking after 60 seconds

	CurrentSafeZoneRadius = InitialSafeZoneRadius;
	bIsShrinking = false;
	TimeUntilShrink = TimeBeforeShrinkStart;
	SafeZoneCenter = FVector(0.f, 0.f, 0.f); // Center of map

	// Set default pawn class
	static ConstructorHelpers::FClassFinder<APawn> PlayerPawnBPClass(TEXT("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"));
	if (PlayerPawnBPClass.Class != NULL)
	{
		DefaultPawnClass = PlayerPawnBPClass.Class;
	}
}

void ARealisticRoyaleGameMode::BeginPlay()
{
	Super::BeginPlay();

	CurrentSafeZoneRadius = InitialSafeZoneRadius;
	TimeUntilShrink = TimeBeforeShrinkStart;
	bIsShrinking = false;

	UE_LOG(LogTemp, Log, TEXT("Battle Royale Match Started! Safe Zone will shrink in %.1f seconds"), TimeUntilShrink);
}

void ARealisticRoyaleGameMode::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	// Handle countdown to shrink
	if (!bIsShrinking)
	{
		TimeUntilShrink -= DeltaTime;
		if (TimeUntilShrink <= 0.f)
		{
			bIsShrinking = true;
			TimeUntilShrink = 0.f;
			UE_LOG(LogTemp, Log, TEXT("Safe Zone is now shrinking!"));
		}
	}
	else
	{
		// Shrink the zone
		CurrentSafeZoneRadius = FMath::Max(0.f, CurrentSafeZoneRadius - (SafeZoneShrinkSpeed * DeltaTime));
		
		// Apply damage to players outside zone
		ApplyZoneDamage();
	}

	// Check win condition
	TArray<AActor*> Pawns;
	UGameplayStatics::GetAllActorsOfClass(GetWorld(), APawn::StaticClass(), Pawns);
	
	int32 AlivePlayers = 0;
	for (AActor* Pawn : Pawns)
	{
		if (Pawn && !Pawn->IsPendingKill() && Pawn->GetInstigatorController())
		{
			AlivePlayers++;
		}
	}

	if (AlivePlayers <= 1)
	{
		// Match Over
		UE_LOG(LogTemp, Log, TEXT("Match Over! %d players remaining"), AlivePlayers);
		// TODO: Trigger end game sequence
	}
}

void ARealisticRoyaleGameMode::ApplyZoneDamage()
{
	TArray<AActor*> Pawns;
	UGameplayStatics::GetAllActorsOfClass(GetWorld(), APawn::StaticClass(), Pawns);

	for (AActor* Pawn : Pawns)
	{
		if (!Pawn || Pawn->IsPendingKill()) continue;

		FVector PawnLocation = Pawn->GetActorLocation();
		float DistanceFromCenter = UKismetMathLibrary::VDist2D(PawnLocation, SafeZoneCenter);

		if (DistanceFromCenter > CurrentSafeZoneRadius)
		{
			// Player is outside the safe zone
			// Apply damage over time
			UGameplayStatics::ApplyDamage(Pawn, DamageOutsideZonePerSecond * GetWorld()->GetDeltaSeconds(), nullptr, this, UDamageType::StaticClass());
			
			// Optional: Add visual/audio warning to player
		}
	}
}

void ARealisticRoyaleGameMode::CheckPlayerElimination()
{
	// Logic handled in ApplyZoneDamage and standard death handling
}

void ARealisticRoyaleGameMode::UpdateZoneParameters()
{
	// Can be expanded to change shrink speed or damage in phases
}
