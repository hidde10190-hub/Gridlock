// Copyright 2024 RealisticRoyale. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "RealisticRoyaleCharacter.generated.h"

/**
 * Main character class for the Battle Royale game.
 * Handles movement, building mode, and weapon handling.
 */
UCLASS()
class REALISTicroyale_API ARealisticRoyaleCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	ARealisticRoyaleCharacter();

protected:
	virtual void BeginPlay() override;

public:	
	// Movement
	UFUNCTION(BlueprintCallable, Category = "Movement")
	void Sprint(bool bWantsToSprint);

	UFUNCTION(BlueprintCallable, Category = "Movement")
	void CrouchToggle();

	// Building System
	UFUNCTION(BlueprintCallable, Category = "Building")
	void ToggleBuildMode();

	UFUNCTION(BlueprintCallable, Category = "Building")
	void PlaceBuilding();

	UFUNCTION(BlueprintCallable, Category = "Building")
	void RotateBuildingPreview();

	// Weapon System
	UFUNCTION(BlueprintCallable, Category = "Weapon")
	void FireWeapon();

	UFUNCTION(BlueprintCallable, Category = "Weapon")
	void ReloadWeapon();

	UFUNCTION(BlueprintCallable, Category = "Weapon")
	void SwitchWeapon(int32 SlotIndex);

	// Camera & Aim
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	class USpringArmComponent* CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	class UCameraComponent* FollowCamera;

	// State Variables
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "State")
	bool bIsInBuildMode;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "State")
	bool bIsSprinting;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "State")
	float BuildRotationStep;

private:
	// Internal Helpers
	void UpdateCharacterSpeed();
	void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;
};
