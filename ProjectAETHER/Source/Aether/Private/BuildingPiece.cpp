// Copyright 2024 Project AETHER. All Rights Reserved.

#include "BuildingPiece.h"
#include "Components/StaticMeshComponent.h"

ABuildingPiece::ABuildingPiece()
{
	PrimaryActorTick.bCanEverTick = true;

	MeshComponent = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("MeshComponent"));
	RootComponent = MeshComponent;

	BuildingType = EBuildingType::Wall;
	MaxHealth = 500.0f;
	Health = MaxHealth;
	BuildCost = 10; // Wood cost equivalent

	MeshComponent->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	MeshComponent->SetCollisionObjectType(ECC_WorldDynamic);
}

void ABuildingPiece::BeginPlay()
{
	Super::BeginPlay();
	
	UpdateMeshForType();
}

void ABuildingPiece::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
}

void ABuildingPiece::SetBuildingType(EBuildingType NewType)
{
	BuildingType = NewType;
	UpdateMeshForType();
}

void ABuildingPiece::TakeDamage(float DamageAmount)
{
	Health -= DamageAmount;
	
	if (Health <= 0.0f)
	{
		// Destroy the building piece
		Destroy();
	}
}

void ABuildingPiece::Repair(float Amount)
{
	Health = FMath::Clamp(Health + Amount, 0.0f, MaxHealth);
}

void ABuildingPiece::UpdateMeshForType()
{
	// In a full implementation, this would load different meshes for each building type
	// For now, we'll just change material or color to indicate type
	
	if (!MeshComponent) return;

	switch (BuildingType)
	{
	case EBuildingType::Wall:
		// Load wall mesh
		break;
	case EBuildingType::Floor:
		// Load floor mesh
		break;
	case EBuildingType::Stair:
		// Load stair mesh
		break;
	case EBuildingType::Roof:
		// Load roof mesh
		break;
	}

	// Placeholder: Change material color based on type
	// This would be replaced with actual mesh loading in production
}
