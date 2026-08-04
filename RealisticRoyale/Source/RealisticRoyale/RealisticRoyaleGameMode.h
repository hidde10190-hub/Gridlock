// Copyright 2024 RealisticRoyale. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "RealisticRoyaleGameMode.generated.h"

/**
 * Battle Royale Game Mode.
 * Handles the shrinking safe zone, player elimination, and match flow.
 */
UCLASS()
class REALISTicroyale_API ARealisticRoyaleGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ARealisticRoyaleGameMode();

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

public:
	// Match Configuration
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	float InitialSafeZoneRadius;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	float SafeZoneShrinkSpeed; // cm per second

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	float DamageOutsideZonePerSecond;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	float TimeBeforeShrinkStart;

	// State
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Battle Royale")
	float CurrentSafeZoneRadius;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Battle Royale")
	bool bIsShrinking;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Battle Royale")
	float TimeUntilShrink;

	// Zone Location (Simple circular zone centered at origin for prototype)
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	FVector SafeZoneCenter;

private:
	void ApplyZoneDamage();
	void CheckPlayerElimination();
	void UpdateZoneParameters();
};
