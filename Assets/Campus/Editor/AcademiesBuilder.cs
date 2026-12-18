using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

// Only the two academies and their shared walkways / garden layer are replaced.
// Individual meshes, materials and colliders stay editable in the two saved prefabs.
public static partial class CampusBuilder
{
    const string AcRoot = "Assets/Campus/Academies";
    const string AcInput = "Library/AcademiesImport/Yuhui";

    static Material AcademyMaterial(Swatch swatch)
    {
        if (!swatch.key.StartsWith("Ac", StringComparison.Ordinal))
        {
            var shared = AssetDatabase.LoadAssetAtPath<Material>($"{Materials}/{swatch.key}.mat");
            if (shared) return shared;
        }
        string folder = AcRoot + "/材质";
        var mat = AssetDatabase.LoadAssetAtPath<Material>($"{folder}/{swatch.key}.mat");
        if (mat) return mat;
        mat = SwatchMaterial(swatch, folder);
        if (swatch.key is "AcLamp" or "AcRoomLamp")
        {
            mat.EnableKeyword("_EMISSION");
            mat.SetColor("_EmissionColor", mat.GetColor("_BaseColor").linear * 1.5f);
        }
        if (swatch.key is "AcGold" or "AcSteel" or "AcRoof" or "AcScreen")
        {
            mat.SetFloat("_Smoothness", .41f);
            mat.SetFloat("_Metallic", .22f);
        }
        if (swatch.key is "AcGlass" or "AcClear" or "AcSmoke")
        {
            var color = mat.GetColor("_BaseColor");
            color.a = swatch.key == "AcClear" ? .2f : swatch.key == "AcSmoke" ? .74f : .49f;
            mat.SetColor("_BaseColor", color);
            mat.SetFloat("_Smoothness", .71f);
            TransparentGlass(mat);
        }
        EditorUtility.SetDirty(mat);
        return mat;
    }

    static void TransparentGlass(Material mat)
    {
        mat.SetFloat("_Surface", 1);
        mat.SetFloat("_Blend", 0);
        mat.SetFloat("_SrcBlend", (int)BlendMode.SrcAlpha);
        mat.SetFloat("_DstBlend", (int)BlendMode.OneMinusSrcAlpha);
        mat.SetFloat("_SrcBlendAlpha", (int)BlendMode.One);
        mat.SetFloat("_DstBlendAlpha", (int)BlendMode.OneMinusSrcAlpha);
        mat.SetFloat("_ZWrite", 0);
        mat.SetOverrideTag("RenderType", "Transparent");
        mat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
        mat.SetShaderPassEnabled("ShadowCaster", false);
        mat.SetShaderPassEnabled("DepthOnly", false);
        mat.renderQueue = (int)RenderQueue.Transparent;
    }

    static string AcademyPath(string key) => $"{AcRoot}/{Names[key].label}.prefab";

    static void SaveAcademyAsset(GameObject root, string key)
    {
        PrefabUtility.SaveAsPrefabAsset(root, AcademyPath(key), out bool success);
        if (!success) throw new IOException(AcademyPath(key));
    }

    static void GenerateAcademies()
    {
        if (!File.Exists(AcInput + ".json") || !File.Exists(AcInput + ".obj"))
            throw new FileNotFoundException("请在工程根目录运行 python Tools/Academies/unity_export.py");
        var map = JsonUtility.FromJson<Layout>(File.ReadAllText(AcInput + ".json"));
        Directory.CreateDirectory(AcRoot + "/材质");
        Directory.CreateDirectory(AcRoot + "/配套");
        foreach (var key in new[]{"Boya","Chengyi"})
            foreach (var p in map.parts.Where(p => p.key.StartsWith(key) && !string.IsNullOrEmpty(p.floor)))
                Directory.CreateDirectory($"{AcRoot}/{Names[key].label}/{p.floor}");
        AssetDatabase.Refresh();
        var materials = map.palette.ToDictionary(s => s.key, AcademyMaterial);
        var meshes = ReadGeometry(map, materials, AcInput);
        foreach (string key in new[]{"Boya","Chengyi"})
        {
            var root = new GameObject(Names[key].label);
            root.transform.position = key == "Boya" ? new Vector3(90.75f,0,129) : new Vector3(-84.5f,0,132.5f);
            try
            {
                var pieces = map.parts.Where(p => p.key.StartsWith(key) && !string.IsNullOrEmpty(p.floor));
                AssetDatabase.StartAssetEditing();
                try
                {
                    foreach (var story in pieces.GroupBy(p=>p.floor).OrderBy(g=>g.First().level))
                    {
                        var parent = new GameObject(story.Key).transform;
                        parent.SetParent(root.transform, false);
                        parent.localPosition = Vector3.up * story.First().level;
                        string folder = $"{AcRoot}/{root.name}/{story.Key}";
                        if (story.Key == "二层")
                        {
                            var light = new GameObject("普通教室补光").AddComponent<Light>();
                            light.transform.SetParent(parent, false);
                            light.transform.localPosition = new Vector3(5, 3, -25.4f);
                            light.type = LightType.Point;
                            light.range = 8f;
                            light.color = new Color(1f, .965f, .93f);
                            light.intensity = 13;
                            light.shadows = LightShadows.None;
                        }
                        foreach (var part in story)
                        {
                            var go = new GameObject(part.label);
                            go.transform.SetParent(parent, false);
                            go.transform.position = part.origin;
                            var geometry = meshes[part.key];
                            go.AddComponent<MeshFilter>().sharedMesh = geometry.Save(part.label,folder);
                            go.AddComponent<MeshRenderer>().sharedMaterials = geometry.slots.ToArray();
                            if (meshes.TryGetValue(part.key + "_collision", out var hull))
                                go.AddComponent<MeshCollider>().sharedMesh = hull.Save(part.label + " · 碰撞", folder,true);
                        }
                    }
                }
                finally { AssetDatabase.StopAssetEditing(); }
                SaveAcademyAsset(root,key);
            }
            finally { Object.DestroyImmediate(root); }
        }
        foreach (var key in new[]{"Walkways","Gardens"})
        {
            var data = map.parts.Single(p=>p.key == key);
            var root = PlacePart(null,data,meshes[key],AcRoot + "/配套");
            try { SaveAcademyAsset(root,key); }
            finally { Object.DestroyImmediate(root); }
        }
        AssetDatabase.SaveAssets();
    }

    static void ConnectAcademies(Scene scene)
    {
        var campus = scene.GetRootGameObjects().Single(o=>o.name=="玉林市育辉高级中学").transform;
        var jobs = new[]{"Boya","Chengyi","Walkways","Gardens"}.Select(key =>
        {
            var entry = Names[key];
            var old = campus.Find(entry.group + "/" + entry.label);
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(AcademyPath(key));
            if (!old || !prefab) throw new InvalidDataException("书院或配套资产缺失 " + entry.label);
            return (old,prefab);
        }).ToArray();
        foreach (var (old,prefab) in jobs)
        {
            if (PrefabUtility.GetCorrespondingObjectFromSource(old.gameObject)==prefab) continue;
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, old.parent);
            go.transform.localPosition = prefab.transform.localPosition;
            go.transform.SetSiblingIndex(old.GetSiblingIndex());
            Object.DestroyImmediate(old.gameObject);
        }
        if (File.Exists(DistrictPath(Gym))) ConnectDistricts(scene);
        EditorSceneManager.MarkSceneDirty(scene);
    }

    [MenuItem("育辉校园/更新博雅和诚意书院")]
    public static void ImportAcademies()
    {
        if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        var scene = EditorSceneManager.OpenScene(ScenePath,OpenSceneMode.Single);
        GenerateAcademies();
        ConnectAcademies(scene);
        if (!EditorSceneManager.SaveScene(scene)) throw new IOException(ScenePath);
        FrameAcademyBridge();
    }

    [MenuItem("育辉校园/书院视角/南望博雅与弘毅连廊")]
    public static void FrameAcademyBridge()
    {
        var view = SceneView.lastActiveSceneView;
        if (!view) return;
        var rotation = Quaternion.Euler(7.7f,180,0);
        view.LookAt(new Vector3(48.45f,14.85f,148.6f)+rotation*Vector3.forward*32,rotation,16,false);
    }

    [MenuItem("育辉校园/书院视角/诚意书院西侧")]
    public static void FrameChengyi()
    {
        if (SceneView.lastActiveSceneView)
            SceneView.lastActiveSceneView.LookAt(new Vector3(-101,9,133),Quaternion.Euler(16,120,0),44,false);
    }
}
