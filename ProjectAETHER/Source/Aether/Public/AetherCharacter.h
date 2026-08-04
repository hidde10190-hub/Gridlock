// Copyright 2024 Project AETHER. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "InputActionValue.h"
#include "AetherCharacter.generated.h"

class UCameraComponent;
class USpringArmComponent;
class UWeaponBase;
class UBuildingPiece;

UENUM(BlueprintType)
enum class EBuildingType : uint8
{
	Wall,
	Floor,
	Stair,
	Roof
};

UCLASS(config=Game)
class AAetherCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AAetherCharacter();

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

	// Movement
	void Move(const FInputActionValue& Value);
	void Look(const FInputActionValue& Value);
	void Sprint();
	void StopSprinting();
	void CrouchStart();
	void CrouchEnd();
	void JumpStart();

	// Combat
	void Fire();
	void AimDownSights();
	void StopAimDownSights();
	void Reload();
	void SwitchWeapon();

	// Building
	void EnterBuildingMode();
	void ExitBuildingMode();
	void RotateBuildingPiece();
	void PlaceBuildingPiece();
	void SelectWall();
	void SelectFloor();
	void SelectStair();
	void SelectRoof();

	// Interaction
	void Interact();

private:
	// Components
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Camera)
	UCameraComponent* FollowCamera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Camera)
	USpringArmComponent* CameraBoom;

	// Combat
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Combat)
	TSubclassOf<UWeaponBase> StartingWeaponClass;

	UPROPERTY()
	UWeaponBase* CurrentWeapon;

	UPROPERTY()
	TArray<UWeaponBase*> InventoryWeapons;

	// Building
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Building)
	TSubclassOf<ABuildingPiece> BuildingPieceClass;

	UPROPERTY()
	ABuildingPiece* CurrentBuildingPreview;

	UPROPERTY()
	EBuildingType SelectedBuildingType;

	bool bIsInBuildingMode;
	bool bIsAiming;
	bool bIsSprinting;

	// Stats
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Stats)
	float MaxHealth;

	UPROPERTY(ReplicatedUsing=OnHealthChanged, BlueprintReadWrite, Category = Stats)
	float CurrentHealth;

	UFUNCTION()
	void OnHealthChanged(float OldHealth, float NewHealth);

public:
	// Getters
	FORCEINLINE UCameraComponent* GetFollowCamera() const { return FollowCamera; }
	FORCEINLINE UWeaponBase* GetCurrentWeapon() const { return CurrentWeapon; }
	FORCEINLINE bool IsInBuildingMode() const { return bIsInBuildingMode; }
	FORCEINLINE float GetHealth() const { return CurrentHealth; }
};
