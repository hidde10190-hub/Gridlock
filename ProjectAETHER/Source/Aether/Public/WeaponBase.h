// Copyright 2024 Project AETHER. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WeaponBase.generated.h"

UENUM(BlueprintType)
enum class EWeaponType : uint8
{
	AssaultRifle,
	SniperRifle,
	Shotgun,
	Pistol,
	SMG,
	EnergyRifle, // Original weapon type
	GravityLauncher // Original weapon type
};

UCLASS()
class UAETHER_API UWeaponBase : public UObject
{
	GENERATED_BODY()

public:
	UWeaponBase();

	// Weapon properties
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	FString WeaponName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	EWeaponType WeaponType;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	float Damage;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	float FireRate;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	float Range;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	int32 MagazineSize;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	int32 CurrentAmmo;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	int32 ReserveAmmo;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	float ReloadTime;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	bool bIsAutomatic;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Weapon)
	float AccuracySpread;

	UPROPERTY()
	bool bIsFiring;

	UPROPERTY()
	bool bIsReloading;

	UPROPERTY()
	bool bIsAiming;

	// Functions
	UFUNCTION(BlueprintCallable, Category = Weapon)
	virtual void Fire();

	UFUNCTION(BlueprintCallable, Category = Weapon)
	virtual void Reload();

	UFUNCTION(BlueprintCallable, Category = Weapon)
	virtual void OnAimStart();

	UFUNCTION(BlueprintCallable, Category = Weapon)
	virtual void OnAimEnd();

	UFUNCTION(BlueprintCallable, Category = Weapon)
	virtual void StopFire();

protected:
	FTimerHandle FireTimerHandle;
	FTimerHandle ReloadTimerHandle;

	virtual void InternalFire();
	void InternalReload();
};
