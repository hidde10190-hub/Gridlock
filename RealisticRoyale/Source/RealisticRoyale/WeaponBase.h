// Copyright 2024 RealisticRoyale. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WeaponBase.generated.h"

/**
 * Base class for all weapons in the game.
 * Inherit from this to create original weapons (Assault Rifles, Shotguns, Snipers, etc.)
 */
UCLASS()
class REALISTicroyale_API AWeaponBase : public AActor
{
	GENERATED_BODY()
	
public:	
	AWeaponBase();

protected:
	virtual void BeginPlay() override;

public:	
	// Core Weapon Functions
	UFUNCTION(BlueprintCallable, Category = "Weapon")
	void Fire();

	UFUNCTION(BlueprintCallable, Category = "Weapon")
	void Reload();

	UFUNCTION(BlueprintCallable, Category = "Weapon")
	void Equip(ACharacter* NewOwner);

	UFUNCTION(BlueprintCallable, Category = "Weapon")
	void Unequip();

	// Weapon Properties
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon|Stats")
	float Damage;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon|Stats")
	float FireRate; // Rounds per second

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon|Stats")
	float Range;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon|Stats")
	float ReloadTime;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon|Stats")
	int32 MagazineSize;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon|Stats")
	int32 CurrentAmmo;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapon|Stats")
	bool bIsAutomatic;

	// State
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon|State")
	bool bCanFire;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon|State")
	bool bIsReloading;

	// Components
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon|Components")
	class USkeletalMeshComponent* WeaponMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Weapon|Components")
	class UArrowComponent* MuzzleFlashLocation;

	// Effects
	UPROPERTY(EditAnywhere, Category = "Weapon|Effects")
	UParticleSystem* MuzzleFlashParticle;

	UPROPERTY(EditAnywhere, Category = "Weapon|Effects")
	USoundBase* FireSound;

	UPROPERTY(EditAnywhere, Category = "Weapon|Effects")
	USoundBase* ReloadSound;

private:
	ACharacter* CharacterOwner;
	FTimerHandle ReloadTimerHandle;

	void ProcessHit(const FHitResult& Hit);
	void StartReloadTimer();
	void FinishReload();
};
