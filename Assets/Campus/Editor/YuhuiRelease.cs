#if UNITY_STANDALONE_OSX
using System;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using MacSettings = UnityEditor.OSXStandalone.UserBuildSettings;

public static class YuhuiRelease
{
    // Run with -buildTarget StandaloneOSX. The CLI passes --output as -buildOutput.
    public static void BuildMacUniversal()
    {
        var args = Environment.GetCommandLineArgs();
        int index = Array.IndexOf(args, "-buildOutput");
        if (index < 0 || index + 1 >= args.Length ||
            !args[index + 1].EndsWith(".app", StringComparison.OrdinalIgnoreCase))
            throw new BuildFailedException("Provide -buildOutput <path>/yuhui.app");

        var previous = MacSettings.architecture;
        bool xcode = MacSettings.createXcodeProject;
        try
        {
            MacSettings.architecture = OSArchitecture.x64ARM64;
            MacSettings.createXcodeProject = false;
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = new[] { "Assets/Scenes/Yuhui.unity" },
                locationPathName = args[index + 1],
                target = BuildTarget.StandaloneOSX,
                options = BuildOptions.None
            });
            if (report.summary.result != BuildResult.Succeeded)
                throw new BuildFailedException($"macOS build ended with {report.summary.result}");
        }
        finally
        {
            MacSettings.architecture = previous;
            MacSettings.createXcodeProject = xcode;
        }
    }
}
#endif
