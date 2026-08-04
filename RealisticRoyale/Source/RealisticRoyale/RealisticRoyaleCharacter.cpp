// Copyright Epic Games, Inc. All Rights Reserved.

#include "RealisticRoyaleCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputActionValue.h"
#include "GameFramework/SpringArmComponent.h"

ARealisticRoyaleCharacter::ARealisticRoyaleCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	BaseWalkSpeed = 600.0f;
	SprintSpeed = 900.0f;
	bIsSprinting = false;
	bIsInBuildMode = false;

	GetCapsuleComponent()->InitCapsuleSize(42.f, 96.0f);

	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0.0f, 500.0f, 0.0f);
	GetCharacterMovement()->MaxWalkSpeed = BaseWalkSpeed;

	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = 400.0f;
	CameraBoom->bUsePawnControlRotation = true;

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;
}

void ARealisticRoyaleCharacter::BeginPlay()
{
	Super::BeginPlay();

	if (APlayerController* PlayerController = Cast<APlayerController>(Controller))
	{
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PlayerController->GetLocalPlayer()))
		{
			Subsystem->AddMappingContext(MappingContext, 0);
		}
	}
}

void ARealisticRoyaleCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
}

void ARealisticRoyaleCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	check(PlayerInputComponent);
	UEnhancedInputComponent* EnhancedInputComponent = CastChecked<UEnhancedInputComponent>(PlayerInputComponent);

	if (MoveAction) EnhancedInputComponent->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ARealisticRoyaleCharacter::Move);
	if (LookAction) EnhancedInputComponent->BindAction(LookAction, ETriggerEvent::Triggered, this, &ARealisticRoyaleCharacter::Look);
	if (JumpAction) EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Started, this, &ACharacter::Jump);
	if (JumpAction) EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Completed, this, &ACharacter::StopJumping);
	if (SprintAction) EnhancedInputComponent->BindAction(SprintAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::Sprint);
	if (SprintAction) EnhancedInputComponent->BindAction(SprintAction, ETriggerEvent::Completed, this, &ARealisticRoyaleCharacter::StopSprinting);
	if (CrouchAction) EnhancedInputComponent->BindAction(CrouchAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::ToggleCrouch);
	if (BuildModeAction) EnhancedInputComponent->BindAction(BuildModeAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::ToggleBuildMode);
	if (RotateBuildAction) EnhancedInputComponent->BindAction(RotateBuildAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::RotateBuilding);
	if (FireAction) EnhancedInputComponent->BindAction(FireAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::Fire);
	if (ReloadAction) EnhancedInputComponent->BindAction(ReloadAction, ETriggerEvent::Started, this, &ARealisticRoyaleCharacter::Reload);
}

void ARealisticRoyaleCharacter::Move(const FInputActionValue& Value)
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

void ARealisticRoyaleCharacter::Look(const FInputActionValue& Value)
{
	FVector2D LookAxisVector = Value.Get<FVector2D>();

	if (Controller != nullptr)
	{
		AddControllerYawInput(LookAxisVector.X);
		AddControllerPitchInput(LookAxisVector.Y);
	}
}

void ARealisticRoyaleCharacter::Sprint()
{
	bIsSprinting = true;
	GetCharacterMovement()->MaxWalkSpeed = SprintSpeed;
}

void ARealisticRoyaleCharacter::StopSprinting()
{
	bIsSprinting = false;
	GetCharacterMovement()->MaxWalkSpeed = BaseWalkSpeed;
}

void ARealisticRoyaleCharacter::ToggleCrouch()
{
	if (bIsCrouched) UnCrouch();
	else Crouch();
}

void ARealisticRoyaleCharacter::ToggleBuildMode()
{
	bIsInBuildMode = !bIsInBuildMode;
	// TODO: Spawn building preview mesh here
	if (bIsInBuildMode)
	{
		// Disable weapon, show grid
	}
	else
	{
		// Enable weapon, hide grid
	}
}

void ARealisticRoyaleCharacter::RotateBuilding()
{
	if (!bIsInBuildMode) return;
	// TODO: Rotate preview mesh by 90 degrees
}

void ARealisticRoyaleCharacter::PlaceBuilding()
{
	if (!bIsInBuildMode) return;
	// TODO: Spawn actual building actor at preview location
}

void ARealisticRoyaleCharacter::Fire()
{
	if (bIsInBuildMode)
	{
		PlaceBuilding();
		return;
	}
	// TODO: Implement weapon firing logic
}

void ARealisticRoyaleCharacter::Reload()
{
	// TODO: Implement reload logic
}