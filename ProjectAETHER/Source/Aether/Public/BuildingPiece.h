// Copyright 2024 Project AETHER. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AetherCharacter.h"
#include "BuildingPiece.generated.h"

UCLASS()
class AAETHER_API ABuildingPiece : public AActor
{
	GENERATED_BODY()

public:
	ABuildingPiece();

protected:
	virtual void BeginPlay() override;

public:
	virtual void Tick(float DeltaTime) override;

	// Building properties
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Building)
	EBuildingType BuildingType;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Building)
	float Health;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Building)
	float MaxHealth;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Building)
	int32 BuildCost;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Components)
	UStaticMeshComponent* MeshComponent;

	// Functions
	UFUNCTION(BlueprintCallable, Category = Building)
	void SetBuildingType(EBuildingType NewType);

	UFUNCTION(BlueprintCallable, Category = Building)
	void TakeDamage(float DamageAmount);

	UFUNCTION(BlueprintCallable, Category = Building)
	void Repair(float Amount);

private:
	void UpdateMeshForType();
};
