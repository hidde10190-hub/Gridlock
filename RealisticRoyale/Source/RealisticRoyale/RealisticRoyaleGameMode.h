// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "RealisticRoyaleGameMode.generated.h"

UCLASS(minimalapi)
class ARealisticRoyaleGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ARealisticRoyaleGameMode();

protected:
	virtual void StartMatch() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	float SafeZoneRadius;
	float ShrinkRate;
	float CurrentTime;
	bool bZoneShrinking;
};