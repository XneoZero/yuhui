using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

// Incremental import using the campus OBJ reader. The saved prefabs have no Python dependency.
public static partial class CampusBuilder
{
    const string HyRoot = "Assets/Campus/Hongyi";
    const string HySource = "Library/HongyiImport/Hongyi";
    const string HongyiPrefab = HyRoot + "/弘毅楼.prefab";
    const string HyCampus = "玉林市育辉高级中学";
    static readonly string[] HyRelated = { "Library", "Access", "Walkways", "Site", "Gardens" };
    static readonly string[] HyLevels = { "场地", "首层", "二层", "三层", "四层", "五层", "屋顶", "主体" };

    static string RelatedLabel(string key) => key == "Access" ? "思源食堂 · 西侧楼梯" : Names[key].label;
    static string RelatedPath(string key) => $"{HyRoot}/配套/{RelatedLabel(key)}.prefab";

    static Material HongyiMaterial(Swatch entry)
    {
        var shared = AssetDatabase.LoadAssetAtPath<Material>($"{Materials}/{entry.key}.mat");
        if (shared) return shared;
        var path = $"{HyRoot}/材质";
        var existing = AssetDatabase.LoadAssetAtPath<Material>($"{path}/{entry.key}.mat");
        if (existing) return existing;
        var material = SwatchMaterial(entry, path);
        if (entry.key == "HyRoof") material.SetFloat("_Smoothness", .39f);
        if (entry.key is "LobbyGlass" or "HySouthGlass")
        {
            Color tint = material.GetColor("_BaseColor");
            tint.a = entry.key == "LobbyGlass" ? .23f : .56f;
            material.SetColor("_BaseColor", tint);
            material.SetFloat("_Surface", 1f);
            material.SetFloat("_Blend", 0f);
            material.SetFloat("_Smoothness", .75f);
            material.SetFloat("_SrcBlend", (int)BlendMode.SrcAlpha);
            material.SetFloat("_DstBlend", (int)BlendMode.OneMinusSrcAlpha);
            material.SetFloat("_SrcBlendAlpha", (int)BlendMode.One);
            material.SetFloat("_DstBlendAlpha", (int)BlendMode.OneMinusSrcAlpha);
            material.SetFloat("_ZWrite", 0f);
            material.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            material.SetOverrideTag("RenderType", "Transparent");
            material.SetShaderPassEnabled("ShadowCaster", false);
            material.SetShaderPassEnabled("DepthOnly", false);
            material.renderQueue = (int)RenderQueue.Transparent;
        }
        EditorUtility.SetDirty(material);
        return material;
    }

    static void SaveHyPrefab(GameObject root, string path)
    {
        PrefabUtility.SaveAsPrefabAsset(root, path, out bool success);
        if (!success) throw new IOException(path);
    }

    static void GenerateHongyi()
    {
        if (!File.Exists(HySource + ".json") || !File.Exists(HySource + ".obj"))
            throw new FileNotFoundException("先从项目根目录运行 python Tools/Hongyi/unity_export.py。");
        var map = JsonUtility.FromJson<Layout>(File.ReadAllText(HySource + ".json"));
        foreach (var level in HyLevels) Directory.CreateDirectory($"{HyRoot}/网格/{level}");
        Directory.CreateDirectory(HyRoot + "/配套");
        Directory.CreateDirectory(HyRoot + "/材质");
        AssetDatabase.Refresh();
        var materials = map.palette.ToDictionary(s => s.key, HongyiMaterial);
        var meshes = ReadGeometry(map, materials, HySource);
        var origin = new Vector3(0f, 0f, 85.75f);
        var root = new GameObject("弘毅楼");
        root.transform.position = origin;
        try
        {
            // Render and physics meshes for every part share a pivot and follow the same parent.
            AssetDatabase.StartAssetEditing();
            try
            {
                foreach (string level in HyLevels)
                {
                    var pieces = map.parts.Where(p => p.floor == level).ToArray();
                    var group = new GameObject(level).transform;
                    group.SetParent(root.transform, false);
                    group.localPosition = Vector3.up * pieces.First().level;
                    var directory = $"{HyRoot}/网格/{level}";
                    foreach (var p in pieces)
                    {
                        var part = new GameObject(p.label);
                        part.transform.SetParent(group, false);
                        part.transform.position = p.origin;
                        var geometry = meshes[p.key];
                        part.AddComponent<MeshFilter>().sharedMesh = geometry.Save(p.label, directory);
                        part.AddComponent<MeshRenderer>().sharedMaterials = geometry.slots.ToArray();
                        if (meshes.TryGetValue(p.key + "_collision", out var hull))
                            part.AddComponent<MeshCollider>().sharedMesh = hull.Save(p.label + " · 碰撞", directory, true);
                    }
                }
            }
            finally { AssetDatabase.StopAssetEditing(); }
            SaveHyPrefab(root, HongyiPrefab);
        }
        finally { Object.DestroyImmediate(root); }

        foreach (string key in HyRelated)
        {
            var part = map.parts.Single(p => p.key == key);
            var support = PlacePart(null, part, meshes[key], HyRoot + "/配套");
            try
            {
                support.name = RelatedLabel(key);
                SaveHyPrefab(support, RelatedPath(key));
            }
            finally { Object.DestroyImmediate(support); }
        }
        AssetDatabase.SaveAssets();
    }

    static void ConnectHongyi(Scene scene)
    {
        var campus = scene.GetRootGameObjects().Single(o => o.name == HyCampus).transform;
        Transform Old(string key) => campus.Find(Names[key].group + "/" + Names[key].label);
        var objects = new List<(Transform old, GameObject prefab)>();
        foreach (string key in HyRelated.Prepend("Hongyi"))
        {
            string path = key == "Hongyi" ? HongyiPrefab : RelatedPath(key);
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (!prefab) throw new FileNotFoundException(path);
            var node = Old(key);
            if (!node) node = campus.Find(Names[key].group + "/" + prefab.name);
            if (!node) throw new InvalidDataException($"找不到原场景对象 {Names[key].label}");
            if (PrefabUtility.GetCorrespondingObjectFromSource(node.gameObject) == prefab) continue;
            objects.Add((node, prefab));
        }
        foreach (var (old, prefab) in objects)
        {
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, old.parent);
            go.transform.localPosition = prefab.transform.localPosition;
            go.transform.SetSiblingIndex(old.GetSiblingIndex());
            Object.DestroyImmediate(old.gameObject);
        }
        var lobby = Old("Lobby");
        if (lobby) Object.DestroyImmediate(lobby.gameObject);
        var study = scene.GetRootGameObjects().FirstOrDefault(o => o.name == "室内补光")?.transform.Find("心理教室");
        if (study) study.position = new Vector3(14.88f, 14.1f, 115.625f);
        if (File.Exists(AcademyPath("Boya")) && File.Exists(AcademyPath("Chengyi"))) ConnectAcademies(scene);
        EditorSceneManager.MarkSceneDirty(scene);
    }

    [MenuItem("育辉校园/更新弘毅楼与接桥")]
    public static void ImportHongyi()
    {
        if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
        GenerateHongyi();
        ConnectHongyi(scene);
        if (!EditorSceneManager.SaveScene(scene)) throw new IOException(ScenePath);
        FrameHongyi();
    }

    [MenuItem("育辉校园/定位到弘毅楼")]
    public static void FrameHongyi()
    {
        var building = GameObject.Find(HyCampus + "/02 教学区/弘毅楼");
        if (!building || !SceneView.lastActiveSceneView) return;
        Selection.activeGameObject = building;
        SceneView.lastActiveSceneView.LookAt(new Vector3(0, 11, 84), Quaternion.Euler(21, -31, 0), 58);
    }
}
