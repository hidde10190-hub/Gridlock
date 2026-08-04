// Copyright 2024 RealisticRoyale. All Rights Reserved.

using UnrealBuildTool;

public class RealisticRoyale : ModuleRules
{
	public RealisticRoyale(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		
		PublicDependencyModuleNames.AddRange(new string[] 
		{ 
			"Core", 
			"CoreUObject", 
			"Engine", 
			"InputCore",
			"EnhancedInput"
		});

		PrivateDependencyModuleNames.AddRange(new string[] 
		{ 
			"Slate", 
			"SlateCore" 
		});

		// Uncomment if you are using online features
		// PublicDependencyModuleNames.Add("OnlineSubsystem");
		// if ((Target.Platform == UnrealPlatform.Win64))
		// {
		//     PublicDependencyModuleNames.Add("OnlineSubsystemSteam");
		// }
	}
}
