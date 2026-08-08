// Copyright 2024 Project AETHER. All Rights Reserved.

#include "AetherCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "WeaponBase.h"
#include "BuildingPiece.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"

AAetherCharacter::AAetherCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	// Camera setup for realistic FPS/TPS view
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = 300.0f;
	CameraBoom->bUsePawnControlRotation = true;
	CameraBoom->bEnableCameraLag = true;
	CameraBoom->CameraLagSpeed = 15.0f;

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;

	// Character movement - realistic physics
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0.0f, 500.0f, 0.0f);
	GetCharacterMovement()->JumpZVelocity = 600.0f;
	GetCharacterMovement()->AirControl = 0.2f;
	GetCharacterMovement()->MaxWalkSpeed = 600.0f;
	GetCharacterMovement()->MaxWalkSpeedCrouched = 300.0f;
	GetCharacterMovement->GroundFriction = 8.0f;
	GetCharacterMovement->BrakingDecelerationWalking = 1000.0f;

	// Stats
	MaxHealth = 100.0f;
	CurrentHealth = MaxHealth;

	// Building
	bIsInBuildingMode = false;
	bIsAiming = false;
	bIsSprinting = false;
	SelectedBuildingType = EBuildingType::Wall;

	// Auto possess
	AutoPossessPlayer = EAutoReceiveInput::Player0;
}

void AAetherCharacter::BeginPlay()
{
	Super::BeginPlay();

	// Add Input Mapping Context
	if (APlayerController* PlayerController = Cast<APlayerController>(Controller))
	{
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PlayerController->GetLocalPlayer()))
		{
			// Note: You'll need to create actual Input Mapping Contexts in the editor
			// This is placeholder logic
		}
	}

	// Spawn starting weapon
	if (StartingWeaponClass)
	{
		CurrentWeapon = GetWorld()->SpawnActor<UWeaponBase>(StartingWeaponClass);
		CurrentWeapon->AttachToComponent(GetMesh(), FAttachmentTransformRules::SnapToTargetNotIncludingScale, TEXT("WeaponSocket"));
		InventoryWeapons.Add(CurrentWeapon);
	}
}

void AAetherCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	// Handle building preview
	if (bIsInBuildingMode && CurrentBuildingPreview)
	{
		// Update preview location based on trace
		// Implementation will be added with full building system
	}
}

void AAetherCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	// Set up action bindings using Enhanced Input
	if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		// Movement
		// Note: You'll need to create actual Input Actions in the editor
		// EnhancedInputComponent->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AAetherCharacter::Move);
		// EnhancedInputComponent->BindAction(LookAction, ETriggerEvent::Triggered, this, &AAetherCharacter::Look);
		
		// Placeholder for standard input component binding
		PlayerInputComponent->BindAxis("MoveForward", this, &AAetherCharacter::Move);
		PlayerInputComponent->BindAxis("MoveRight", this, &AAetherCharacter::Move);
		PlayerInputComponent->BindAxis("LookUp", this, &AAetherCharacter::Look);
		PlayerInputComponent->BindAxis("Turn", this, &AAetherCharacter::Look);
		
		PlayerInputComponent->BindAction("Jump", IE_Pressed, this, &AAetherCharacter::JumpStart);
		PlayerInputComponent->BindAction("Sprint", IE_Pressed, this, &AAetherCharacter::Sprint);
		PlayerInputComponent->BindAction("Sprint", IE_Released, this, &AAetherCharacter::StopSprinting);
		PlayerInputComponent->BindAction("Crouch", IE_Pressed, this, &AAetherCharacter::CrouchStart);
		PlayerInputComponent->BindAction("Crouch", IE_Released, this, &AAetherCharacter::CrouchEnd);
		
		// Combat
		PlayerInputComponent->BindAction("Fire", IE_Pressed, this, &AAetherCharacter::Fire);
		PlayerInputComponent->BindAction("Aim", IE_Pressed, this, &AAetherCharacter::AimDownSights);
		PlayerInputComponent->BindAction("Aim", IE_Released, this, &AAetherCharacter::StopAimDownSights);
		PlayerInputComponent->BindAction("Reload", IE_Pressed, this, &AAetherCharacter::Reload);
		PlayerInputComponent->BindAction("SwitchWeapon", IE_Pressed, this, &AAetherCharacter::SwitchWeapon);
		
		// Building
		PlayerInputComponent->BindAction("BuildMode", IE_Pressed, this, &AAetherCharacter::EnterBuildingMode);
		PlayerInputComponent->BindAction("BuildMode", IE_Released, this, &AAetherCharacter::ExitBuildingMode);
		PlayerInputComponent->BindAction("RotateBuilding", IE_Pressed, this, &AAetherCharacter::RotateBuildingPiece);
		PlayerInputComponent->BindAction("PlaceBuilding", IE_Pressed, this, &AAetherCharacter::PlaceBuildingPiece);
		PlayerInputComponent->BindAction("SelectWall", IE_Pressed, this, &AAetherCharacter::SelectWall);
		PlayerInputComponent->BindAction("SelectFloor", IE_Pressed, this, &AAetherCharacter::SelectFloor);
		PlayerInputComponent->BindAction("SelectStair", IE_Pressed, this, &AAetherCharacter::SelectStair);
		PlayerInputComponent->BindAction("SelectRoof", IE_Pressed, this, &AAetherCharacter::SelectRoof);
		
		// Interaction
		PlayerInputComponent->BindAction("Interact", IE_Pressed, this, &AAetherCharacter::Interact);
	}
}

void AAetherCharacter::Move(const FInputActionValue& Value)
{
	FVector2D MovementVector = Value.Get<FVector2D>();

	if (Controller != nullptr)
	{
		const FRotator Rotation = Controller->GetControlRotation();
		const FRotator YawRotation(0, Rotation.Yaw, 0);

		const FVector ForwardDirection = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X);
		const FVector RightDirection = FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y);

		AddMovementInput(ForwardDirection, MovementVector.Y);
		AddMovementInput(RightDirection, MovementVector.X);
	}
}

void AAetherCharacter::Move(float Value)
{
	// Axis version for legacy input
	if (Value != 0.0f)
	{
		AddMovementInput(GetActorForwardVector(), Value);
	}
}

void AAetherCharacter::Look(const FInputActionValue& Value)
{
	FVector2D LookAxisVector = Value.Get<FVector2D>();

	if (Controller != nullptr)
	{
		AddControllerYawInput(LookAxisVector.X);
		AddControllerPitchInput(LookAxisVector.Y);
	}
}

void AAetherCharacter::Sprint()
{
	bIsSprinting = true;
	GetCharacterMovement()->MaxWalkSpeed = 900.0f; // Sprint speed
}

void AAetherCharacter::StopSprinting()
{
	bIsSprinting = false;
	GetCharacterMovement()->MaxWalkSpeed = 600.0f; // Normal walk speed
}

void AAetherCharacter::CrouchStart()
{
	if (!bIsInBuildingMode)
	{
		Crouch();
	}
}

void AAetherCharacter::CrouchEnd()
{
	UnCrouch();
}

void AAetherCharacter::JumpStart()
{
	if (!bIsInBuildingMode)
	{
		Jump();
	}
}

void AAetherCharacter::Fire()
{
	if (CurrentWeapon && !bIsInBuildingMode)
	{
		CurrentWeapon->Fire();
	}
}

void AAetherCharacter::AimDownSights()
{
	if (CurrentWeapon)
	{
		bIsAiming = true;
		CameraBoom->TargetArmLength = 100.0f; // Zoom in
		CameraBoom->bEnableCameraLag = false;
		CurrentWeapon->OnAimStart();
	}
}

void AAetherCharacter::StopAimDownSights()
{
	if (CurrentWeapon)
	{
		bIsAiming = false;
		CameraBoom->TargetArmLength = 300.0f; // Reset zoom
		CameraBoom->bEnableCameraLag = true;
		CurrentWeapon->OnAimEnd();
	}
}

void AAetherCharacter::Reload()
{
	if (CurrentWeapon)
	{
		CurrentWeapon->Reload();
	}
}

void AAetherCharacter::SwitchWeapon()
{
	// Cycle through inventory weapons
	if (InventoryWeapons.Num() > 1)
	{
		int32 CurrentIndex = InventoryWeapons.Find(CurrentWeapon);
		int32 NextIndex = (CurrentIndex + 1) % InventoryWeapons.Num();
		
		UWeaponBase* NewWeapon = InventoryWeapons[NextIndex];
		// Attachment logic would go here
		CurrentWeapon = NewWeapon;
	}
}

void AAetherCharacter::EnterBuildingMode()
{
	bIsInBuildingMode = true;
	
	// Spawn building preview
	if (BuildingPieceClass && !CurrentBuildingPreview)
	{
		CurrentBuildingPreview = GetWorld()->SpawnActor<ABuildingPiece>(BuildingPieceClass);
		CurrentBuildingPreview->SetActorHiddenInGame(true); // Hidden until valid placement
		CurrentBuildingPreview->SetActorEnableCollision(false);
	}
}

void AAetherCharacter::ExitBuildingMode()
{
	bIsInBuildingMode = false;
	
	if (CurrentBuildingPreview)
	{
		CurrentBuildingPreview->Destroy();
		CurrentBuildingPreview = nullptr;
	}
}

void AAetherCharacter::RotateBuildingPiece()
{
	if (CurrentBuildingPreview)
	{
		FRotator CurrentRot = CurrentBuildingPreview->GetActorRotation();
		CurrentBuildingPreview->SetActorRotation(FRotator(CurrentRot.Pitch, CurrentRot.Yaw + 90.0f, CurrentRot.Roll));
	}
}

void AAetherCharacter::PlaceBuildingPiece()
{
	if (bIsInBuildingMode && CurrentBuildingPreview)
	{
		// Trace to find placement location
		FHitResult HitResult;
		FVector Start = FollowCamera->GetComponentLocation();
		FVector End = Start + FollowCamera->GetForwardVector() * 500.0f;
		
		if (GetWorld()->LineTraceSingleByChannel(HitResult, Start, End, ECC_Visibility))
		{
			// Spawn actual building piece at hit location
			ABuildingPiece* PlacedPiece = GetWorld()->SpawnActor<ABuildingPiece>(BuildingPieceClass, HitResult.Location, CurrentBuildingPreview->GetActorRotation());
			PlacedPiece->SetBuildingType(SelectedBuildingType);
			
			// Could add resource cost check here
		}
	}
}

void AAetherCharacter::SelectWall()
{
	SelectedBuildingType = EBuildingType::Wall;
}

void AAetherCharacter::SelectFloor()
{
	SelectedBuildingType = EBuildingType::Floor;
}

void AAetherCharacter::SelectStair()
{
	SelectedBuildingType = EBuildingType::Stair;
}

void AAetherCharacter::SelectRoof()
{
	SelectedBuildingType = EBuildingType::Roof;
}

void AAetherCharacter::Interact()
{
	// Interaction with objects, loot, etc.
	FHitResult HitResult;
	FVector Start = FollowCamera->GetComponentLocation();
	FVector End = Start + FollowCamera->GetForwardVector() * 300.0f;
	
	if (GetWorld()->LineTraceSingleByChannel(HitResult, Start, End, ECC_Visibility))
	{
		// Handle interaction with hit actor
		AActor* HitActor = HitResult.GetActor();
		if (HitActor)
		{
			// Call interact function on the actor if it has one
			HitActor->NotifyHit(this, nullptr, HitResult);
		}
	}
}

void AAetherCharacter::OnHealthChanged(float OldHealth, float NewHealth)
{
	if (NewHealth <= 0.0f)
	{
		// Handle death
		// Could trigger game mode elimination logic
	}
}
