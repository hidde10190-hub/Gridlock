// Copyright 2024 Project AETHER. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Aether.generated.h"

UCLASS()
class UAETHER_API UAetherFunctionLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	// Utility functions for game logic
	UFUNCTION(BlueprintCallable, Category = "Aether|Utils")
	static float CalculateDamage(float BaseDamage, float Distance, float FalloffStart);
};
