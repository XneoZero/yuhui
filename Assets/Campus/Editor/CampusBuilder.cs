using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

// Editor-only importer for Tools/Campus/generate.py. The saved scene is self-contained.
[Unity.Scripting.LifecycleManagement.NoAutoStaticsCleanup] // Immutable part labels and floor names.
public static partial class CampusBuilder
{
    const string Source = "SourceArt/Export/Yuhui";
    const string ScenePath = "Assets/Scenes/Yuhui.unity";
    const string Materials = "Assets/Campus/Materials";
    const string Meshes = "Assets/Campus/Models";

    #pragma warning disable CS0649 // Populated by JsonUtility.
    [Serializable] class Swatch { public string key, hex; }
    [Serializable] class Box { public Vector3 center, size; public float yaw; }
    [Serializable] class Part { public string key, floor, label; public float level; public Vector3 origin; public Box[] boxes; }
    [Serializable] class Layout { public Swatch[] palette; public Part[] parts; }
    #pragma warning restore CS0649

    static readonly Dictionary<string, (string group, string label)> Names = new()
    {
        ["SouthGate"] = ("01 校门与道路", "南门 · 学校主入口"),
        ["Site"] = ("01 校门与道路", "地面与铺装"),
        ["Roads"] = ("01 校门与道路", "道路与围墙"),
        ["Walkways"] = ("01 校门与道路", "二层环廊与露天连廊"),
        ["LakeGallery"] = ("01 校门与道路", "育心湖 · 一层回廊与宿舍共用入口"),
        ["Access"] = ("01 校门与道路", "楼梯与三层心理教室"),
        ["Terraces"] = ("01 校门与道路", "场地台地与地面步梯"),
        ["Hongyi"] = ("02 教学区", "弘毅楼 · 综合楼"),
        ["Lobby"] = ("02 教学区", "弘毅楼 · 挑高大厅与东西架空层"),
        ["Chengyi"] = ("02 教学区", "诚意书院"),
        ["Xingzhi"] = ("02 教学区", "行知书院"),
        ["Boya"] = ("02 教学区", "博雅书院"),
        ["Library"] = ("02 教学区", "图书馆 · 屋顶平台与东侧报告厅"),
        ["Xingjian"] = ("03 文体区", "行健体艺馆"),
        ["Mingde"] = ("03 文体区", "明德演艺厅"),
        ["ClockTower"] = ("03 文体区", "钟楼"),
        ["Grandstand"] = ("03 文体区", "主席台与看台"),
        ["Track"] = ("03 文体区", "400 米跑道"),
        ["Football"] = ("03 文体区", "足球场"),
        ["Basketball"] = ("03 文体区", "篮球场"),
        ["Volleyball"] = ("03 文体区", "排球场"),
        ["Xianzhu"] = ("04 生活区", "贤竹雅苑"),
        ["Xingui"] = ("04 生活区", "馨桂雅苑"),
        ["Huilan"] = ("04 生活区", "惠兰雅苑"),
        ["Jinsong"] = ("04 生活区", "劲松雅苑"),
        ["Siyuan"] = ("04 生活区", "思源食堂"),
        ["YuxinLake"] = ("05 园林与广场", "育心湖"),
        ["Tongde"] = ("05 园林与广场", "同德园 · 后山"),
        ["RedPavilion"] = ("05 园林与广场", "红柱亭 · 诚意北侧"),
        ["GreyPavilion"] = ("05 园林与广场", "灰白亭 · 贤竹西侧"),
        ["Benyue"] = ("05 园林与广场", "奔月广场"),
        ["Avenue"] = ("05 园林与广场", "行道树"),
        ["Gardens"] = ("05 园林与广场", "庭院绿化"),
        ["Hills"] = ("06 周边", "山林背景"),
    };

    static Material SwatchMaterial(Swatch entry, string folder = Materials)
    {
        string path = $"{folder}/{entry.key}.mat";
        var material = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (material) return material; // Keep adjustments made in the Inspector.
        if (!ColorUtility.TryParseHtmlString(entry.hex, out Color color))
            throw new InvalidDataException(entry.key);
        var shader = Shader.Find("Universal Render Pipeline/Lit");
        if (!shader) throw new InvalidOperationException("Missing URP/Lit");
        material = new Material(shader) { name = entry.key, enableInstancing = true };
        material.SetColor("_BaseColor", color);
        if (entry.key is "MdLight" or "HallLight" or "GymLight" or "RmLight" or "MdLED")
        {
            material.EnableKeyword("_EMISSION");
            material.SetColor("_EmissionColor", color.linear * (entry.key == "MdLED" ? .8f : 1.75f));
        }
        material.SetFloat("_Smoothness", entry.key switch
        {
            "YhPane" or "YhBlue" or "YhReflect" => .59f,
            "Lake" or "LakeJade" or "LakeGleam" => .72f,
            "YhRoof" or "YhFascia" or "YhMetal" => .39f,
            _ => .16f
        });
        AssetDatabase.CreateAsset(material, path);
        return material;
    }

    // The generator emits convex flat faces and a single material per submesh.
    sealed class Geometry
    {
        public readonly List<Material> slots = new();
        readonly List<Vector3> positions = new();
        readonly List<Vector2> uv = new();
        readonly List<List<int>> triangles = new();

        public void Surface(Material material)
        {
            slots.Add(material);
            triangles.Add(new List<int>());
        }

        public void Face(Vector3[] points)
        {
            Vector3 normal = Vector3.Cross(points[1]-points[0], points[2]-points[0]);
            var axis = Mathf.Abs(normal.y) > Mathf.Max(Mathf.Abs(normal.x), Mathf.Abs(normal.z))
                ? 1 : Mathf.Abs(normal.x) > Mathf.Abs(normal.z) ? 0 : 2;
            int start = positions.Count;
            foreach (var v in points)
            {
                positions.Add(v);
                uv.Add(axis == 1 ? new Vector2(v.x,v.z) :
                       axis == 0 ? new Vector2(v.z,v.y) : new Vector2(v.x,v.y));
            }
            var indices = triangles[triangles.Count-1];
            for (int i = 2; i < points.Length; i++)
            {
                indices.Add(start);
                indices.Add(start+i-1);
                indices.Add(start+i);
            }
        }

        public Mesh Save(string key, string folder = Meshes, bool collision = false)
        {
            string path = $"{folder}/{key}.asset";
            var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            bool fresh = !mesh;
            if (fresh) mesh = new Mesh { name = key };
            else mesh.Clear();
            mesh.indexFormat = positions.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16;
            mesh.SetVertices(positions);
            if (!collision) mesh.SetUVs(0, uv);
            mesh.subMeshCount = slots.Count;
            for (int i = 0; i < slots.Count; i++) mesh.SetTriangles(triangles[i], i, false);
            if (!collision)
            {
                mesh.RecalculateNormals();
                mesh.RecalculateTangents();
            }
            mesh.RecalculateBounds();
            if (fresh) AssetDatabase.CreateAsset(mesh, path);
            else EditorUtility.SetDirty(mesh);
            return mesh;
        }
    }

    static Dictionary<string, Geometry> ReadGeometry(Layout map, Dictionary<string, Material> materials, string source = Source)
    {
        var origins = map.parts.ToDictionary(p => p.key, p => p.origin);
        var objects = new Dictionary<string, Geometry>();
        var vertices = new List<Vector3> { Vector3.zero }; // OBJ indexing starts at 1.
        Geometry model = null;
        Vector3 origin = default;
        float Number(string s) => float.Parse(s, CultureInfo.InvariantCulture);
        foreach (var line in File.ReadLines(source + ".obj"))
        {
            var a = line.Split(' ');
            switch (a[0])
            {
                case "o":
                    origin = origins[a[1]];
                    objects.Add(a[1], model = new Geometry());
                    break;
                case "v":
                    vertices.Add(new Vector3(Number(a[1]), Number(a[2]), Number(a[3])) - origin);
                    break;
                case "usemtl":
                    model.Surface(materials[a[1]]);
                    break;
                case "f":
                    var points = new Vector3[a.Length-1];
                    for (int i = 1; i < a.Length; i++) points[i-1] = vertices[int.Parse(a[i])];
                    model.Face(points);
                    break;
            }
        }
        return objects;
    }

    static GameObject PlacePart(Transform parent, Part p, Geometry geometry, string folder = Meshes)
    {
        var go = new GameObject(Names[p.key].label);
        go.transform.SetParent(parent, false);
        go.transform.localPosition = p.origin;
        go.AddComponent<MeshFilter>().sharedMesh = geometry.Save(p.key, folder);
        go.AddComponent<MeshRenderer>().sharedMaterials = geometry.slots.ToArray();
        if (p.key == "Tongde")
            go.AddComponent<MeshCollider>().sharedMesh = go.GetComponent<MeshFilter>().sharedMesh;
        if (p.boxes.Length == 0) return go;
        var collision = new GameObject("碰撞");
        collision.transform.SetParent(go.transform, false);
        foreach (var box in p.boxes)
        {
            var holder = collision;
            if (Mathf.Abs(box.yaw) > .001f)
            {
                holder = new GameObject("转角");
                holder.transform.SetParent(collision.transform, false);
                holder.transform.localPosition = box.center - p.origin;
                holder.transform.localRotation = Quaternion.Euler(0, box.yaw, 0);
            }
            var collider = holder.AddComponent<BoxCollider>();
            collider.size = box.size;
            if (holder == collision) collider.center = box.center - p.origin;
        }
        return go;
    }

    // Follow the same import chain as ConnectHongyi. A partial project can
    // still fall back to the base model for any stage that is not installed.
    static HashSet<string> ReplacedParts()
    {
        var keys = new HashSet<string>();
        if (!File.Exists(HongyiPrefab)) return keys;
        keys.UnionWith(HyRelated);
        keys.Add("Hongyi");
        keys.Add("Lobby");
        if (!HasAcademies) return keys;
        keys.UnionWith(AcademyKeys);
        if (!HasDistricts) return keys;
        keys.UnionWith(DistrictSupport);
        keys.UnionWith(DistrictMerged);
        keys.Add("Xingjian");
        return keys;
    }

    static void LightingAndPlayer()
    {
        var sun = UnityEngine.Object.FindAnyObjectByType<Light>();
        sun.name = "午后阳光";
        sun.transform.rotation = Quaternion.Euler(46, 34, 0);
        sun.color = new Color(1, .945f, .85f);
        sun.intensity = 2.3f;
        sun.shadows = LightShadows.Soft;
        RenderSettings.sun = sun;
        RenderSettings.ambientMode = AmbientMode.Trilight;
        RenderSettings.ambientSkyColor = new Color(.75f, .83f, .92f);
        RenderSettings.ambientEquatorColor = new Color(.62f, .67f, .72f);
        RenderSettings.ambientGroundColor = new Color(.49f, .49f, .45f);
        RenderSettings.fog = true;
        RenderSettings.fogMode = FogMode.Linear;
        RenderSettings.fogColor = new Color(.76f, .845f, .9f);
        RenderSettings.fogStartDistance = 135;
        RenderSettings.fogEndDistance = 590;

        var player = new GameObject("校园漫游");
        player.transform.position = new Vector3(0, .08f, -19);
        var controller = player.AddComponent<CharacterController>();
        controller.center = Vector3.up * .9f;
        controller.height = 1.8f;
        controller.radius = .32f;
        controller.stepOffset = .31f;
        controller.skinWidth = .035f;
        controller.minMoveDistance = 0;
        var camera = Camera.main;
        camera.transform.SetParent(player.transform, false);
        camera.transform.localPosition = Vector3.up * 1.65f;
        camera.transform.localRotation = Quaternion.Euler(-6, 0, 0);
        camera.fieldOfView = 63;
        camera.nearClipPlane = .18f;
        camera.farClipPlane = 850;
        camera.GetUniversalAdditionalCameraData().renderPostProcessing = true;
        player.AddComponent<CampusWalk>();
        var lighting = new GameObject("室内补光").transform;
        void Fill(string title, float x, float y, float z, float range, float intensity)
        {
            var light = new GameObject(title).AddComponent<Light>();
            light.transform.SetParent(lighting, false);
            light.transform.position = new Vector3(x,y,z);
            light.type = LightType.Point;
            light.color = new Color(1,.94f,.84f);
            light.intensity = intensity;
            light.range = range;
            light.shadows = LightShadows.None;
        }
        Fill("大厅", 0, 5.7f, 60, 12, 30);
        Fill("西侧屏幕", -17.5f, 5.7f, 56.17f, 9, 18);
        Fill("乒乓球区", -29, 5.8f, 58, 10, 26);
        Fill("篮球场南", -85, 11, 38, 22, 125);
        Fill("篮球场北", -85, 11, 55, 22, 125);
        Fill("美术教室", -70, 7.6f, 48, 6, 12);
        Fill("明德观众席", 77, 11, 42, 20, 90);
        Fill("明德舞台", 77, 9.6f, 60, 16, 95);
        Fill("报告厅", 14, 2.9f, 131.5f, 7, 13);
        Fill("心理教室", 15, 14.1f, 114.5f, 6.5f, 12);
        Fill("食堂西区", 127, 7.1f, 246, 15, 43);
        Fill("食堂东区", 161, 7.1f, 246, 15, 43);
        Fill("宿舍样间", -193.5f, 13.63f, 257.8f, 7, 13);
        Fill("教室样间", -19.75f, 10, 151.55f, 10, 21);
        Fill("舞蹈室", -88.6f, 7.9f, 27.8f, 11, 22);
        Fill("合唱室", -88.6f, 7.9f, 65.2f, 11, 22);
        var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>("Assets/Settings/PC_RPAsset.asset");
        pipeline.shadowDistance = 155;
        pipeline.mainLightShadowmapResolution = 4096;
        pipeline.msaaSampleCount = 4;
        EditorUtility.SetDirty(pipeline);
    }

    [MenuItem("育辉校园/定位到全景")]
    public static void FrameCampus()
    {
        if (SceneView.lastActiveSceneView)
            SceneView.lastActiveSceneView.LookAt(new Vector3(-38, 5, 145), Quaternion.Euler(48, 0, 0), 183);
    }

    [MenuItem("育辉校园/从源模型重建场景")]
    public static void Build()
    {
        if (!File.Exists(Source + ".obj") || !File.Exists(Source + ".json"))
            throw new FileNotFoundException("先在项目根目录运行 python Tools/Campus/generate.py。");
        if (!Application.isBatchMode)
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (File.Exists(ScenePath) && !EditorUtility.DisplayDialog("重建育辉校园",
                "将覆盖 Yuhui 场景和生成的网格。请先备份手工调整的场景和模型。", "重建", "取消")) return;
        }
        var layout = JsonUtility.FromJson<Layout>(File.ReadAllText(Source + ".json"));
        Directory.CreateDirectory(Meshes);
        Directory.CreateDirectory(Materials);
        AssetDatabase.Refresh();
        var materials = layout.palette.ToDictionary(s => s.key, s => SwatchMaterial(s));
        var models = ReadGeometry(layout, materials);
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/SampleScene.unity", OpenSceneMode.Single);
        var root = new GameObject("玉林市育辉高级中学");
        var replaced = ReplacedParts();
        foreach (var group in layout.parts.GroupBy(p => Names[p.key].group).OrderBy(g => g.Key))
        {
            var section = new GameObject(group.Key);
            section.transform.SetParent(root.transform, false);
            foreach (var p in group)
            {
                // Keep the name and sibling index for the replacement pass,
                // without writing a mesh that would be discarded immediately.
                if (replaced.Contains(p.key))
                    new GameObject(Names[p.key].label).transform.SetParent(section.transform, false);
                else
                    PlacePart(section.transform, p, models[p.key]);
            }
        }
        LightingAndPlayer();
        if (File.Exists(HongyiPrefab)) ConnectHongyi(scene);
        if (!EditorSceneManager.SaveScene(scene, ScenePath)) throw new IOException(ScenePath);
        EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
        AssetDatabase.SaveAssets();
        FrameCampus();
    }
}
