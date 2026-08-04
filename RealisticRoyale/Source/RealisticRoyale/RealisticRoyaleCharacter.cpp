// Copyright 2024 RealisticRoyale. All Rights Reserved.

#include "RealisticRoyaleCharacter.h"
#include "GameFramework/SpringArmComponent.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/InputComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"

ARealisticRoyaleCharacter::ARealisticRoyaleCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	// Camera setup for third-person view
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = 400.0f;
	CameraBoom->bUsePawnControlRotation = true;
	CameraBoom->SocketOffset = FVector(0.f, 30.f, 60.f); // Offset for better view

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;

	// Default movement settings
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0.0f, 500.0f, 0.0f);
	GetCharacterMovement()->JumpZVelocity = 700.0f;
	GetCharacterMovement()->AirControl = 0.35f;
	GetCharacterMovement()->MaxWalkSpeed = 600.0f;
	GetCharacterMovement()->MaxWalkSpeedCrouched = 300.0f;
	GetCharacterMovement()->GroundFriction = 8.0f;
	GetCharacterMovement()->BrakingDecelerationWalking = 1200.0f;

	// State initialization
	bIsInBuildMode = false;
	bIsSprinting = false;
	BuildRotationStep = 90.0f;
}

void ARealisticRoyaleCharacter::BeginPlay()
{
	Super::BeginPlay();
}

void ARealisticRoyaleCharacter::Sprint(bool bWantsToSprint)
{
	if (bIsInBuildMode) return; // Cannot sprint while building

	bIsSprinting = bWantsToSprint;
	UpdateCharacterSpeed();
}

void ARealisticRoyaleCharacter::CrouchToggle()
{
	if (bIsInBuildMode) return;

	if (GetCharacterMovement()->IsMovingOnGround())
	{
		ToggleCrouch();
	}
}

void ARealisticRoyaleCharacter::ToggleBuildMode()
{
	bIsInBuildMode = !bIsInBuildMode;
	
	if (bIsInBuildMode)
	{
		// Enter build mode: reduce speed, show preview
		GetCharacterMovement()->MaxWalkSpeed = 400.0f;
		// TODO: Spawn building preview actor
	}
	else
	{
		// Exit build mode: restore speed, hide preview
		UpdateCharacterSpeed();
		// TODO: Destroy building preview actor
	}
}

void ARealisticRoyaleCharacter::PlaceBuilding()
{
	if (!bIsInBuildMode) return;

	// TODO: Raycast to find placement location
	// TODO: Snap to grid
	// TODO: Spawn building actor (Wall, Floor, Stair, Roof)
	// TODO: Consume resources
	UE_LOG(LogTemp, Log, TEXT("Building Placed!"));
}

void ARealisticRoyaleCharacter::RotateBuildingPreview()
{
	if (!bIsInBuildMode) return;

	// TODO: Rotate current building preview by BuildRotationStep
	UE_LOG(LogTemp, Log, TEXT("Rotating Building Preview"));
}

void ARealisticRoyaleCharacter::FireWeapon()
{
	if (bIsInBuildMode) return;

	// TODO: Get current weapon
	// TODO: Perform line trace for hit detection
	// TODO: Apply damage
	// TODO: Play fire effects and sound
	// TODO: Handle recoil
	UE_LOG(LogTemp, Log, TEXT("Firing Weapon!"));
}

void ARealisticRoyaleCharacter::ReloadWeapon()
{
	if (bIsInBuildMode) return;

	// TODO: Play reload animation
	// TODO: Wait for montage to finish
	// TODO: Refill ammo
	UE_LOG(LogTemp, Log, TEXT("Reloading Weapon..."));
}

void ARealisticRoyaleCharacter::SwitchWeapon(int32 SlotIndex)
{
	if (bIsInBuildMode) return;

	// TODO: Switch to weapon in SlotIndex (0-4)
	// TODO: Play equip animation
	UE_LOG(LogTemp, Log, TEXT("Switching to Weapon Slot %d"), SlotIndex);
}

void ARealisticRoyaleCharacter::UpdateCharacterSpeed()
{
	float TargetSpeed = bIsSprinting ? 900.0f : 600.0f;
	
	if (GetCharacterMovement()->IsCrouching())
	{
		TargetSpeed = 300.0f;
	}

	GetCharacterMovement()->MaxWalkSpeed = FMath::FInterpTo(
		GetCharacterMovement()->MaxWalkSpeed, 
		TargetSpeed, 
		GetWorld()->GetDeltaSeconds(), 
		15.0f
	);
}

void ARealisticRoyaleCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	// Set up action bindings using Enhanced Input
	if (APlayerController* PlayerController = Cast<APlayerController>(GetController()))
	{
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PlayerController->GetLocalPlayer()))
		{
			// TODO: Add Input Mapping Context here
		}
	}

	UEnhancedInputComponent* EnhancedInput = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (EnhancedInput)
	{
		// Movement
		// EnhancedInput->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ARealisticRoyaleCharacter::Move);
		// EnhancedInput->BindAction(LookAction, ETriggerEvent::Triggered, this, &ARealisticRoyaleCharacter::Look);
		
		// Actions
		// EnhancedInput->BindAction(JumpAction, ETriggerEvent::Started, this, &ACharacter::Jump);
		// EnhancedInput->BindAction(SprintAction, ETriggerEvent::Triggered, this, &ARealisticRoyaleCharacter::Sprint);
		// EnhancedInput->BindAction(SprintAction, ETriggerEvent::Completed, this, &ARealisticRoyaleCharacter::Sprint);
		// EnhancedInput->BindAction(BuildModeAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::ToggleBuildMode);
		// EnhancedInput->BindAction(PlaceBuildingAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::PlaceBuilding);
		// EnhancedInput->BindAction(RotateBuildingAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::RotateBuildingPreview);
		// EnhancedInput->BindAction(FireAction, ETriggerEvent::Triggered, this, &ARealisticRoyaleCharacter::FireWeapon);
		// EnhancedInput->BindAction(ReloadAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::ReloadWeapon);
	}
}
