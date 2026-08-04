// Copyright 2024 RealisticRoyale. All Rights Reserved.

#include "WeaponBase.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/ArrowComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Particles/ParticleSystemComponent.h"
#include "Sound/SoundCue.h"

AWeaponBase::AWeaponBase()
{
	PrimaryActorTick.bCanEverTick = false;

	// Weapon Mesh
	WeaponMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("WeaponMesh"));
	RootComponent = WeaponMesh;
	WeaponMesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	WeaponMesh->SetCollisionObjectType(ECC_WorldDynamic);

	// Muzzle Flash Location
	MuzzleFlashLocation = CreateDefaultSubobject<UArrowComponent>(TEXT("MuzzleFlashLocation"));
	MuzzleFlashLocation->SetupAttachment(WeaponMesh);
	MuzzleFlashLocation->SetRelativeLocation(FVector(60.f, 0.f, 0.f)); // Adjust based on mesh

	// Default Stats (Balanced Assault Rifle)
	Damage = 25.0f;
	FireRate = 8.0f; // 8 rounds per second
	Range = 10000.0f; // cm
	ReloadTime = 2.5f;
	MagazineSize = 30;
	CurrentAmmo = 30;
	bIsAutomatic = true;

	// State
	bCanFire = true;
	bIsReloading = false;

	CharacterOwner = nullptr;
}

void AWeaponBase::BeginPlay()
{
	Super::BeginPlay();
}

void AWeaponBase::Fire()
{
	if (!bCanFire || bIsReloading || CurrentAmmo <= 0)
	{
		if (CurrentAmmo <= 0 && !bIsReloading)
		{
			Reload(); // Auto reload on empty
		}
		return;
	}

	CurrentAmmo--;
	bCanFire = false;

	// Spawn muzzle flash effect
	if (MuzzleFlashParticle)
	{
		UGameplayStatics::SpawnEmitterAtLocation(GetWorld(), MuzzleFlashParticle, MuzzleFlashLocation->GetComponentLocation(), MuzzleFlashLocation->GetComponentRotation());
	}

	// Play fire sound
	if (FireSound)
	{
		UGameplayStatics::PlaySoundAtLocation(this, FireSound, GetActorLocation());
	}

	// Perform Hit Scan
	FHitResult Hit;
	FVector Start = MuzzleFlashLocation->GetComponentLocation();
	FVector End = Start + MuzzleFlashLocation->GetForwardVector() * Range;

	FCollisionQueryParams QueryParams;
	QueryParams.AddIgnoredActor(this);
	if (CharacterOwner)
	{
		QueryParams.AddIgnoredActor(CharacterOwner);
	}

	bool bHit = GetWorld()->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, QueryParams);

	if (bHit)
	{
		ProcessHit(Hit);
	}

	// Reset fire rate
	if (bIsAutomatic)
	{
		GetWorldTimerManager().SetTimerForNextTick([this]() { bCanFire = true; });
		// For automatic weapons, a more robust timer based on FireRate would be used in production
	}
	else
	{
		// Semi-automatic: can fire again immediately after trigger release logic (handled in Character)
		bCanFire = true;
	}
}

void AWeaponBase::Reload()
{
	if (bIsReloading || CurrentAmmo == MagazineSize) return;

	bIsReloading = true;

	// Play reload sound
	if (ReloadSound)
	{
		UGameplayStatics::PlaySoundAtLocation(this, ReloadSound, GetActorLocation());
	}

	StartReloadTimer();
}

void AWeaponBase::Equip(ACharacter* NewOwner)
{
	CharacterOwner = NewOwner;
	
	// Attach weapon to character's hand
	if (CharacterOwner)
	{
		AttachToComponent(CharacterOwner->GetRootComponent(), FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		SetActorHiddenInGame(false);
		SetActorEnableCollision(true);
	}
}

void AWeaponBase::Unequip()
{
	// Detach and drop or store
	DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
	SetActorHiddenInGame(true);
	SetActorEnableCollision(false);
	CharacterOwner = nullptr;
}

void AWeaponBase::ProcessHit(const FHitResult& Hit)
{
	if (!Hit.GetActor()) return;

	// Apply damage
	UGameplayStatics::ApplyDamage(Hit.GetActor(), Damage, CharacterOwner ? CharacterOwner->GetController() : nullptr, this, UDamageType::StaticClass());

	// TODO: Add blood particles, decal effects, hit markers here
	UE_LOG(LogTemp, Log, TEXT("Weapon Hit: %s for %f damage"), *Hit.GetActor()->GetName(), Damage);
}

void AWeaponBase::StartReloadTimer()
{
	FTimerDelegate Delegate;
	Delegate.BindUFunction(this, FName("FinishReload"));
	GetWorldTimerManager().SetTimer(ReloadTimerHandle, Delegate, ReloadTime, false);
}

void AWeaponBase::FinishReload()
{
	CurrentAmmo = MagazineSize;
	bIsReloading = false;
	UE_LOG(LogTemp, Log, TEXT("Reload Complete"));
}
