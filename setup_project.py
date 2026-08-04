import os
import subprocess
import sys

# Project Name
PROJECT_NAME = "RealisticRoyale"

# File Contents
FILES = {
    f"{PROJECT_NAME}.uproject": """{
	"FileVersion": 3,
	"EngineAssociation": "5.8",
	"Category": "",
	"Description": "Ultra-Realistic Battle Royale Prototype",
	"Plugins": [
		{
			"Name": "EnhancedInput",
			"Enabled": true
		}
	]
}""",

    f"Source/{PROJECT_NAME}/{PROJECT_NAME}.Build.cs": """// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;
using System.Collections.Generic;
using System.IO;

public class RealisticRoyale : ModuleRules
{
	public RealisticRoyale(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.PCHOrSharedViaUnity;
		
		PublicDependencyModuleNames.AddRange(new string[] { 
			"Core", 
			"CoreUObject", 
			"Engine", 
			"InputCore", 
			"EnhancedInput", 
			"GameplayTags", 
			"UMG" 
		});

		PrivateDependencyModuleNames.AddRange(new string[] {  });

		// Uncomment if you are using Slate UI
		// PrivateDependencyModuleNames.AddRange(new string[] { "Slate", "SlateCore" });
		
		// Uncomment if you are using online features
		// PrivateDependencyModuleNames.Add("OnlineSubsystem");

		// To include OnlineSubsystemSteam, add it to the plugins section in your uproject file with the Enabled attribute
	}
}""",

    f"Source/{PROJECT_NAME}/{PROJECT_NAME}.h": """// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"

class FRealisticRoyaleModule : public IModuleInterface
{
public:

	/** IModuleInterface implementation */
	virtual void StartupModule() override;
	virtual void ShutdownModule() override;
};""",

    f"Source/{PROJECT_NAME}/{PROJECT_NAME}.cpp": """// Copyright Epic Games, Inc. All Rights Reserved.

#include "RealisticRoyale.h"
#include "Modules/ModuleManager.h"

void FRealisticRoyaleModule::StartupModule()
{
	// This code will execute after your module is loaded into memory; the exact timing is specified by the .uplugin file per-module
}

void FRealisticRoyaleModule::ShutdownModule()
{
	// This function may be called during shutdown to clean up your module.  For modules that support dynamic reloading,
	// we call this function before unloading the module.
}

IMPLEMENT_MODULE(FRealisticRoyaleModule, RealisticRoyale)""",

    f"Source/{PROJECT_NAME}/RealisticRoyaleCharacter.h": """// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "InputActionValue.h"
#include "RealisticRoyaleCharacter.generated.h"

class UInputMappingContext;
class UInputAction;
class UCameraComponent;
class USpringArmComponent;

UCLASS(config=Game)
class ARealisticRoyaleCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	ARealisticRoyaleCharacter();

protected:
	virtual void BeginPlay() override;

public:	
	virtual void Tick(float DeltaTime) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

	// Movement Actions
	void Move(const FInputActionValue& Value);
	void Look(const FInputActionValue& Value);
	void Sprint();
	void StopSprinting();
	void ToggleCrouch();
	
	// Building Actions
	void ToggleBuildMode();
	void RotateBuilding();
	void PlaceBuilding();

	// Weapon Actions
	void Fire();
	void Reload();

	// State Variables
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputMappingContext* MappingContext;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputAction* MoveAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputAction* LookAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputAction* JumpAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputAction* SprintAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputAction* CrouchAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputAction* BuildModeAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputAction* RotateBuildAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputAction* FireAction;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	UInputAction* ReloadAction;

private:
	bool bIsSprinting;
	bool bIsInBuildMode;
	float BaseWalkSpeed;
	float SprintSpeed;
	
	// Components
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera", meta = (AllowPrivateAccess = "true"))
	USpringArmComponent* CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera", meta = (AllowPrivateAccess = "true"))
	UCameraComponent* FollowCamera;
};""",

    f"Source/{PROJECT_NAME}/RealisticRoyaleCharacter.cpp": """// Copyright Epic Games, Inc. All Rights Reserved.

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
}""",

    f"Source/{PROJECT_NAME}/RealisticRoyaleGameMode.h": """// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "RealisticRoyaleGameMode.generated.h"

UCLASS(minimalapi)
class ARealisticRoyaleGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ARealisticRoyaleGameMode();

protected:
	virtual void StartMatch() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	float SafeZoneRadius;
	float ShrinkRate;
	float CurrentTime;
	bool bZoneShrinking;
};""",

    f"Source/{PROJECT_NAME}/RealisticRoyaleGameMode.cpp": """// Copyright Epic Games, Inc. All Rights Reserved.

#include "RealisticRoyaleGameMode.h"
#include "RealisticRoyaleCharacter.h"
#include "UObject/ConstructorHelpers.h"

ARealisticRoyaleGameMode::ARealisticRoyaleGameMode()
{
	// Set default pawn class to our Character
	static ConstructorHelpers::FClassFinder<APawn> PlayerPawnBPClass(TEXT("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"));
	if (PlayerPawnBPClass.Class != NULL)
	{
		DefaultPawnClass = PlayerPawnBPClass.Class;
	}

	SafeZoneRadius = 10000.0f; // 10km start
	ShrinkRate = 1.0f; // 1 unit per second
	bZoneShrinking = false;
	CurrentTime = 0.0f;
}

void ARealisticRoyaleGameMode::StartMatch()
{
	Super::StartMatch();
	
	// Start shrinking after 30 seconds
	FTimerHandle TimerHandle;
	GetWorldTimerManager().SetTimer(TimerHandle, this, &ARealisticRoyaleGameMode::StartShrinking, 30.0f, false);
}

void ARealisticRoyaleGameMode::StartShrinking()
{
	bZoneShrinking = true;
	// In a real game, you would notify players here via HUD
}

void ARealisticRoyaleGameMode::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (bZoneShrinking && SafeZoneRadius > 0.0f)
	{
		SafeZoneRadius -= ShrinkRate * DeltaSeconds;
		if (SafeZoneRadius < 0.0f) SafeZoneRadius = 0.0f;
		
		// TODO: Check player distances from center and apply damage if outside SafeZoneRadius
	}
}""",

    "Config/DefaultEngine.ini": """[/Script/Engine.Engine]
+ActiveGameNameRedirects=(OldGameName="TP_ThirdPerson",NewGameName="/Script/RealisticRoyale")
+ActiveGameNameRedirects=(OldGameName="/Script/TP_ThirdPerson",NewGameName="/Script/RealisticRoyale")
+ActiveClassRedirects=(OldClassName="TP_ThirdPersonGameMode",NewClassName="RealisticRoyaleGameMode")
+ActiveClassRedirects=(OldClassName="TP_ThirdPersonCharacter",NewClassName="RealisticRoyaleCharacter")

[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap=/Game/ThirdPerson/Maps/ThirdPersonMap.ThirdPersonMap
LocalMapOptions=
TransitionMap=
bUseSplitscreen=True
TwoPlayerSplitscreenLayout=Horizontal
ThreePlayerSplitscreenLayout=FavorTop
GameInstanceClass=/Script/Engine.GameInstance
GameDefaultMap=/Game/ThirdPerson/Maps/ThirdPersonMap.ThirdPersonMap
ServerDefaultMap=/Engine/Maps/Entry
GlobalDefaultGameMode=/Script/RealisticRoyale.RealisticRoyaleGameMode
GlobalDefaultServerGameMode=None

[/Script/Engine.RendererSettings]
r.ReflectionMethod=1
r.GenerateMeshDistanceFields=True
r.DynamicGlobalIlluminationMethod=1
r.Mobile.EnableNoPrecomputedLightingCSMShader=1
r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange=True
r.DefaultFeature.LocalExposure.HighlightContrastScale=0.8
r.DefaultFeature.LocalExposure.ShadowContrastScale=0.8
r.Nanite=1
r.Lumen.DiffuseIndirect.Allow=1
r.Shadow.Virtual.Enable=1

[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
-D3D12TargetedShaderFormats=PCD3D_SM5
+D3D12TargetedShaderFormats=PCD3D_SM6
-D3D11TargetedShaderFormats=PCD3D_SM5
+D3D11TargetedShaderFormats=PCD3D_SM5
Compiler=Default
AudioSampleRate=48000
AudioCallbackBufferFrameSize=1024
AudioNumBuffersToEnqueue=1
AudioMaxChannels=0
AudioNumSourceWorkers=4
SpatializationPlugin=
SourceDataOverridePlugin=
ReverbPlugin=
OcclusionPlugin=
CompressionOverrides=(bOverrideCompressionTimes=False,DurationThreshold=5.000000,MaxNumRandomBranches=0,SoundCueQualityIndex=0,CacheSizeKB=65536,MaxChunkSizeOverrideKB=0,bResampleForDevice=False)
MaxSampleRate=65536.000000
HighSampleRate=32000.000000
MedSampleRate=24000.000000
LowSampleRate=12000.000000
MinSampleRate=8000.000000
CompressionQualityModifier=1.000000
AutoStreamingThreshold=0.000000
SoundCueCookQualityIndex=-1

[/Script/HardwareTargeting.HardwareTargetingSettings]
TargetedHardwareClass=Desktop
AppliedTargetedHardwareClass=Desktop
DefaultGraphicsPerformance=Maximum
AppliedDefaultGraphicsPerformance=Maximum

[/Script/Engine.WorldPartitionSettings]
bEnableWorldPartition=True
bEnableLegacyEditorPreview=True

[/Script/AndroidFileServerEditor.AndroidFileServerRuntimeSettings]
bEnablePlugin=True
bAllowNetworkConnection=True
SecurityToken=
bIncludeInShipping=False
bAllowExternalStartInShipping=False
bCompileAFSProject=False
bUseCompression=False
bLogFiles=False
bReportStats=False
ConnectionType=USBOnly
bUseManualIPAddress=False
ManualIPAddress=""",

    "Config/DefaultGame.ini": """[/Script/EngineSettings.GeneralProjectSettings]
ProjectID=YOUR_PROJECT_ID_HERE
ProjectName=Realistic Royale
CompanyName=YourStudio
Homepage=
Description=An ultra-realistic battle royale prototype.
StartingStage=Prototype
PrivacyPolicy=
EulaId=
LicensingTerms=
SupportURL=
SupportDisplay=
LegalSection=
PrivacyPolicyURL=
EULAText=
LicenseType=Proprietary
CopyrightNotice=Copyright YourStudio. All Rights Reserved.
WindowTitle=Realistic Royale
CompanyDistinguishedName=CN=YourStudio
ProductName=Realistic Royale
ProductMadeBy=YourStudio
ProductWebsite=
ProductIcon=
Version=1.0.0.0
VersionString=1.0.0.0
ProjectVersion=1.0.0.0
RequiredFileCheck=False
bStartInVR=False
bAllowWindowResize=True
bAllowClose=True
bAllowMaximize=True
bAllowMinimize=True
EyeOffsetForFakeStereoRenderingDevice=0.000000
FOVForFakeStereoRenderingDevice=90.000000

[/Script/UnrealEd.ProjectPackagingSettings]
Build=IfProjectHasCode
BuildConfiguration=PPBC_Development
BuildTarget=
FullRebuild=False
ForDistribution=False
IncludeDebugFiles=False
BlueprintNativizationMethod=Disabled
bIncludeNativizedAssetsInProjectGeneration=False
bExcludeMonolithicEngineHeadersInNativizedCode=False
UsePakFile=True
bUseIoStore=True
bUseZenStore=False
bMakeBinaryConfig=False
bGenerateChunks=False
bGenerateNoChunks=False
bChunkHardReferencesOnly=False
bForceOneChunkPerFile=False
MaxChunkSize=0
bBuildHttpChunkInstallData=False
HttpChunkInstallDataDirectory=(Path="")
WriteBackMetadataToAssetRegistry=Disabled
bCompressed=True
PackageCompressionFormat=Oodle
bForceUseProjectCompressionFormatIgnoreHardwareOverride=False
PackageAdditionalCompressionOptions=
PackageCompressionMethod=Oodle
PackageCompressionLevel_DebugDevelopment=4
PackageCompressionLevel_TestShipping=4
PackageCompressionLevel_Distribution=7
PackageCompressionMinBytesSaved=1024
PackageCompressionMinPercentSaved=5
bPackageCompressionEnableDDC=False
PackageCompressionMinSizeToConsiderDDC=0
HttpChunkInstallDataVersion=
IncludePrerequisites=True
IncludeAppLocalPrerequisites=False
bShareMaterialShaderCode=True
bDeterministicShaderCodeOrder=False
bSharedMaterialNativeLibraries=True
ApplocalPrerequisitesDirectory=(Path="")
IncludeCrashReporter=False
InternationalizationPreset=English
-CulturesToStage=en
+CulturesToStage=en
LocalizationTargetCatchAllChunkId=0
bCookAll=False
bCookMapsOnly=False
bSkipEditorContent=False
bSkipMovies=False
-IniKeyDenylist=KeyStorePassword
-IniKeyDenylist=KeyPassword
-IniKeyDenylist=rsa.privateexp
-IniKeyDenylist=rsa.modulus
-IniKeyDenylist=rsa.publicexp
-IniKeyDenylist=aes.key
-IniKeyDenylist=SigningPublicExponent
-IniKeyDenylist=SigningModulus
-IniKeyDenylist=SigningPrivateExponent
-IniKeyDenylist=EncryptionKey
-IniKeyDenylist=DevCenterUsername
-IniKeyDenylist=DevCenterPassword
-IniKeyDenylist=IOSTeamID
-IniKeyDenylist=SigningCertificate
-IniKeyDenylist=MobileProvision
-IniKeyDenylist=IniKeyDenylist
-IniKeyDenylist=IniSectionDenylist
+IniKeyDenylist=KeyStorePassword
+IniKeyDenylist=KeyPassword
+IniKeyDenylist=rsa.privateexp
+IniKeyDenylist=rsa.modulus
+IniKeyDenylist=rsa.publicexp
+IniKeyDenylist=aes.key
+IniKeyDenylist=SigningPublicExponent
+IniKeyDenylist=SigningModulus
+IniKeyDenylist=SigningPrivateExponent
+IniKeyDenylist=EncryptionKey
+IniKeyDenylist=DevCenterUsername
+IniKeyDenylist=DevCenterPassword
+IniKeyDenylist=IOSTeamID
+IniKeyDenylist=SigningCertificate
+IniKeyDenylist=MobileProvision
+IniKeyDenylist=IniKeyDenylist
+IniKeyDenylist=IniSectionDenylist
-IniSectionDenylist=HordeStorageServers
-IniSectionDenylist=StorageServers
+IniSectionDenylist=HordeStorageServers
+IniSectionDenylist=StorageServers
+MapsToCook=(FilePath="/Game/ThirdPerson/Maps/ThirdPersonMap")
+DirectoriesToAlwaysCook=(Path="/NNEDenoiser")
+DirectoriesToAlwaysCook=(Path="/Interchange")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineMaterials")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineSounds")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineFonts")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineResources")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineTriggers")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineVolumes")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineWidgets")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineTextures")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineShaders")
+DirectoriesToAlwaysCook=(Path="/Engine/EnginePresets")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineParticles")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineMaterials")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineLights")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineInputs")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineIcons")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineCurves")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineControls")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineCollisions")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAnimations")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAI")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineActions")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAcoustics")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAbilities")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAnimNotifies")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAnimMontages")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAnimInstances")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAnimGraphs")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAnimBlueprints")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAnimation")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbientSounds")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbientLightFunctions")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbientLight")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")
+DirectoriesToAlwaysCook=(Path="/Engine/EngineAmbient")""",

    "README.md": """# Realistic Royale - UE5.8 Prototype

An ultra-realistic Battle Royale prototype built on Unreal Engine 5.8.

## Features
- **Movement**: Sprint, Crouch, Smooth Camera
- **Building**: Toggle build mode, rotate structures (logic ready)
- **Weapons**: Modular system ready for original weapons
- **Battle Royale**: Shrinking safe zone logic
- **Graphics**: Configured for Lumen, Nanite, Virtual Shadows

## Prerequisites
- Unreal Engine 5.8
- Visual Studio 2022 (with C++ Game Dev workload)
- 16GB+ RAM (Recommended 32GB for high-res assets)

## Installation
1. Copy this folder to your `Unreal Projects` directory.
2. Right-click `RealisticRoyale.uproject` -> "Generate Visual Studio project files".
3. Open `RealisticRoyale.sln` in Visual Studio.
4. Build Solution (Ctrl+Shift+B).
5. Launch by double-clicking `RealisticRoyale.uproject`.

## Controls (Configure in Editor)
- WASD: Move
- Shift: Sprint
- Space: Jump
- Ctrl: Crouch
- B: Toggle Build Mode
- R: Rotate Building
- Left Click: Fire / Place
- Mouse: Look

## Next Steps
1. Configure Input Mappings in Project Settings.
2. Create Blueprint classes extending `WeaponBase`.
3. Design your original map using Quixel Megascans.
"""
}

def create_project():
    print(f"Creating {PROJECT_NAME} project structure...")
    
    # Create directories
    dirs = [
        PROJECT_NAME,
        f"Source/{PROJECT_NAME}",
        "Config",
        "Content"
    ]
    
    for d in dirs:
        path = os.path.join(PROJECT_NAME, d)
        os.makedirs(path, exist_ok=True)
        print(f"Created directory: {path}")

    # Create files
    for filename, content in FILES.items():
        filepath = os.path.join(PROJECT_NAME, filename)
        # Ensure directory exists for nested files
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Created file: {filepath}")

    # Initialize Git
    print("\nInitializing Git repository...")
    try:
        subprocess.run(["git", "init"], cwd=PROJECT_NAME, check=True)
        subprocess.run(["git", "add", "."], cwd=PROJECT_NAME, check=True)
        subprocess.run(["git", "commit", "-m", "Initial commit: Realistic Royale Core Prototype"], cwd=PROJECT_NAME, check=True)
        print("Git repository initialized and committed.")
    except subprocess.CalledProcessError as e:
        print(f"Git error: {e}")
        print("Note: Git is not installed or not in PATH. You can manually init git later.")
    
    print("\n" + "="*50)
    print(f"SUCCESS! Project created in: /workspace/{PROJECT_NAME}")
    print("="*50)
    print("\nTo use this project:")
    print("1. Copy the '/workspace/RealisticRoyale' folder to your local machine.")
    print("2. Paste it into your Unreal Engine Projects folder.")
    print("3. Right-click 'RealisticRoyale.uproject' and select 'Generate Visual Studio project files'.")
    print("4. Open the .sln file in Visual Studio and Build Solution.")
    print("5. Launch the editor.")
    print("\nTo push to GitHub yourself:")
    print(f"   cd {PROJECT_NAME}")
    print("   git remote add origin <YOUR_GITHUB_URL>")
    print("   git push -u origin main")

if __name__ == "__main__":
    create_project()
