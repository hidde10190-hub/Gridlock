// Copyright 2024 Project AETHER. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "AetherGameMode.generated.h"

UCLASS()
class AAETHER_API AAetherGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AAetherGameMode();

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	// Battle Royale settings
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	float InitialSafeZoneRadius;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	float SafeZoneShrinkSpeed;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	float DamageOutsideZone;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	int32 PlayersRemaining;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Battle Royale")
	int32 TotalPlayers;

	UPROPERTY()
	FVector SafeZoneCenter;

	UPROPERTY()
	float CurrentSafeZoneRadius;

	UPROPERTY()
	bool bZoneIsShrinking;

	UPROPERTY()
	float TimeUntilNextShrink;

public:
	// Functions
	UFUNCTION(BlueprintCallable, Category = "Battle Royale")
	void StartMatch();

	UFUNCTION(BlueprintCallable, Category = "Battle Royale")
	void ShrinkZone();

	UFUNCTION(BlueprintCallable, Category = "Battle Royale")
	float GetDistanceFromSafeZone(FVector Location);

	UFUNCTION(BlueprintCallable, Category = "Battle Royale")
	bool IsInSafeZone(FVector Location);

	UFUNCTION(BlueprintCallable, Category = "Battle Royale")
	void PlayerEliminated(AController* EliminatedController, AController* EliminatorController);

	UFUNCTION(BlueprintCallable, Category = "Battle Royale")
	void UpdateZoneDamage();

	// Getters
	FORCEINLINE float GetCurrentSafeZoneRadius() const { return CurrentSafeZoneRadius; }
	FORCEINLINE FVector GetSafeZoneCenter() const { return SafeZoneCenter; }
	FORCEINLINE int32 GetPlayersRemaining() const { return PlayersRemaining; }
};
