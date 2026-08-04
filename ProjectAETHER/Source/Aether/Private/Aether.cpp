// Copyright 2024 Project AETHER. All Rights Reserved.

#include "Aether.h"

float UAetherFunctionLibrary::CalculateDamage(float BaseDamage, float Distance, float FalloffStart)
{
	if (Distance <= FalloffStart)
	{
		return BaseDamage;
	}

	// Simple linear falloff for now - can be made more complex
	float FalloffMultiplier = FMath::Clamp(1.0f - ((Distance - FalloffStart) / FalloffStart), 0.2f, 1.0f);
	return BaseDamage * FalloffMultiplier;
}
