// Copyright 2024 Project AETHER. All Rights Reserved.

#include "WeaponBase.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Kismet/GameplayStatics.h"
#include "AetherFunctionLibrary.h"

UWeaponBase::UWeaponBase()
{
	WeaponName = TEXT("Base Weapon");
	WeaponType = EWeaponType::AssaultRifle;
	Damage = 25.0f;
	FireRate = 10.0f; // Rounds per second
	Range = 10000.0f;
	MagazineSize = 30;
	CurrentAmmo = MagazineSize;
	ReserveAmmo = 120;
	ReloadTime = 2.0f;
	bIsAutomatic = true;
	AccuracySpread = 2.0f;
	
	bIsFiring = false;
	bIsReloading = false;
	bIsAiming = false;
}

void UWeaponBase::Fire()
{
	if (bIsReloading || CurrentAmmo <= 0)
	{
		if (CurrentAmmo <= 0 && ReserveAmmo > 0)
		{
			Reload();
		}
		return;
	}

	if (bIsAutomatic && !bIsFiring)
	{
		bIsFiring = true;
		InternalFire();
		
		float FireDelay = 1.0f / FireRate;
		GetWorld()->GetTimerManager().SetTimer(FireTimerHandle, this, &UWeaponBase::InternalFire, FireDelay, true);
	}
	else if (!bIsAutomatic)
	{
		InternalFire();
	}
}

void UWeaponBase::InternalFire()
{
	if (CurrentAmmo <= 0)
	{
		StopFire();
		return;
	}

	CurrentAmmo--;

	// Perform line trace for hit detection
	AActor* Owner = GetOuter()->GetClass()->IsChildOf(AActor::StaticClass()) ? Cast<AActor>(GetOuter()) : nullptr;
	if (!Owner) return;

	FVector Start;
	FVector End;
	
	// Get start and end points based on owner
	if (ACharacter* Char = Cast<ACharacter>(Owner))
	{
		UCameraComponent* Camera = Char->FindComponentByClass<UCameraComponent>();
		if (Camera)
		{
			Start = Camera->GetComponentLocation();
			End = Start + Camera->GetForwardVector() * Range;
		}
		else
		{
			Start = Char->GetActorLocation();
			End = Start + Char->GetActorForwardVector() * Range;
		}
	}
	else
	{
		Start = Owner->GetActorLocation();
		End = Start + Owner->GetActorForwardVector() * Range;
	}

	// Add spread
	if (AccuracySpread > 0.0f)
	{
		FVector SpreadDir = UKismetMathLibrary::RandomRotationInCone(End - Start, AccuracySpread).GetUnitSafeVector();
		End = Start + SpreadDir * Range;
	}

	FHitResult HitResult;
	FCollisionQueryParams TraceParams;
	TraceParams.AddIgnoredActor(Owner);

	if (GetWorld()->LineTraceSingleByChannel(HitResult, Start, End, ECC_Visibility, TraceParams))
	{
		// Apply damage
		float ActualDamage = UAetherFunctionLibrary::CalculateDamage(Damage, HitResult.Distance, Range * 0.5f);
		
		AActor* HitActor = HitResult.GetActor();
		if (HitActor)
		{
			UGameplayStatics::ApplyDamage(HitActor, ActualDamage, Owner->GetInstigatorController(), Owner, UDamageType::StaticClass());
			
			// Spawn particles or effects here
		}
	}
}

void UWeaponBase::StopFire()
{
	bIsFiring = false;
	GetWorld()->GetTimerManager().ClearTimer(FireTimerHandle);
}

void UWeaponBase::Reload()
{
	if (bIsReloading || CurrentAmmo == MagazineSize || ReserveAmmo <= 0)
	{
		return;
	}

	bIsReloading = true;
	StopFire();

	GetWorld()->GetTimerManager().SetTimer(ReloadTimerHandle, this, &UWeaponBase::InternalReload, ReloadTime, false);
}

void UWeaponBase::InternalReload()
{
	int32 AmmoNeeded = MagazineSize - CurrentAmmo;
	int32 AmmoToLoad = FMath::Min(AmmoNeeded, ReserveAmmo);
	
	CurrentAmmo += AmmoToLoad;
	ReserveAmmo -= AmmoToLoad;
	
	bIsReloading = false;
}

void UWeaponBase::OnAimStart()
{
	bIsAiming = true;
	AccuracySpread *= 0.5f; // Increase accuracy when aiming
}

void UWeaponBase::OnAimEnd()
{
	bIsAiming = false;
	AccuracySpread /= 0.5f; // Reset accuracy
}
