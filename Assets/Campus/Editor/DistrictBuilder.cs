using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

public static partial class CampusBuilder
{
    const string DistrictInput = "Library/DistrictSupport/Yuhui";
    static readonly string[] DistrictSupport = { "Walkways","Gardens","Avenue","Grandstand","Terraces","SouthGate" };
    static readonly string[] DistrictMerged = { "ClockTower","Huilan","Jinsong","LakeGallery","YuxinLake" };
    static string DistrictPath(string name) => $"{DistrictRoot}/{name}.prefab";
    static bool HasDistricts => File.Exists(DistrictPath(Gym));

    static void SaveDistrict(GameObject root)
    {
        string path = DistrictPath(root.name);
        PrefabUtility.SaveAsPrefabAsset(root,path,out bool success);
        if (!success) throw new IOException(path);
    }

    static void GenerateSupport()
    {
        if (!File.Exists(DistrictInput + ".json") || !File.Exists(DistrictInput + ".obj"))
            throw new FileNotFoundException("先运行 python Tools/Campus/district_support.py");
        var map = JsonUtility.FromJson<Layout>(File.ReadAllText(DistrictInput + ".json"));
        string folder = DistrictRoot + "/配套";
        Directory.CreateDirectory(folder);
        AssetDatabase.Refresh();
        var materials = map.palette.ToDictionary(s => s.key, AcademyMaterial);
        var geometry = ReadGeometry(map,materials,DistrictInput);
        foreach (var key in DistrictSupport)
        {
            var part = map.parts.Single(p => p.key == key);
            var go = PlacePart(null,part,geometry[key],folder);
            try { SaveDistrict(go); }
            finally { Object.DestroyImmediate(go); }
        }
    }

    // The two combined exports already include the clock tower, high stands,
    // gym bridges, lake galleries, dormitories and entrance. Keep one of each.
    static void ConnectDistricts(Scene scene)
    {
        var campus = scene.GetRootGameObjects().Single(o => o.name == HyCampus).transform;
        void Replace(string key, string name)
        {
            var parent = campus.Find(Names[key].group);
            var old = parent.Find(name);
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(DistrictPath(name));
            if (!prefab) throw new FileNotFoundException(DistrictPath(name));
            if (old && PrefabUtility.GetCorrespondingObjectFromSource(old.gameObject) == prefab) return;
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab,parent);
            go.transform.localPosition = prefab.transform.localPosition;
            if (!old) return;
            go.transform.SetSiblingIndex(old.GetSiblingIndex());
            Object.DestroyImmediate(old.gameObject);
        }
        Replace("Xingjian",Gym);
        Replace("Huilan",Lake);
        foreach (string key in DistrictSupport) Replace(key,Names[key].label);
        foreach (string key in DistrictMerged)
        {
            var old = campus.Find(Names[key].group + "/" + Names[key].label);
            if (old) Object.DestroyImmediate(old.gameObject);
        }
        var lights = scene.GetRootGameObjects().Single(o => o.name == "室内补光").transform;
        foreach (var label in new[] { "篮球场南","篮球场北","美术教室","舞蹈室","合唱室" })
        {
            var light = lights.Find(label);
            if (light) Object.DestroyImmediate(light.gameObject);
        }
        if (File.Exists(DoorData)) ConnectDoors(scene);
        EditorSceneManager.MarkSceneDirty(scene);
    }

    static void DistrictLights(Transform root)
    {
        void Add(string label, float x, float y, float z, float range, float intensity)
        {
            var light = new GameObject(label).AddComponent<Light>();
            light.transform.SetParent(root,false);
            light.transform.localPosition = new Vector3(x,y,z);
            light.type = LightType.Point;
            light.range = range;
            light.intensity = intensity;
            light.color = new Color(1,.955f,.89f);
            light.shadows = LightShadows.None;
        }
        if (root.name == Gym)
        {
            Add("篮球场南",0,11,-4,22,125);
            Add("篮球场北",0,11,16,22,125);
            Add("美术教室",26,7.6f,0,7,14);
            Add("音乐教室",26,7.6f,-10,7,14);
            Add("大舞蹈室",9,7.9f,-22,11,22);
            Add("小舞蹈室",-7,7.9f,-22,9,18);
            Add("东翼楼梯",25,6,12,7,11);
        }
        else
        {
            Add("玻璃厅",0,3.3f,6,10,24);
            foreach (int sign in new[] { -1,1 })
            {
                Add(sign < 0 ? "蕙兰入口" : "劲松入口",sign*14,3,7,9,16);
                Add(sign < 0 ? "蕙兰穿堂" : "劲松穿堂",sign*27,3,7,9,16);
            }
        }
    }

    [MenuItem("育辉校园/更新行健体艺馆、双苑与育心湖")]
    public static void ImportDistricts()
    {
        if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
        GenerateSupport();
        GenerateBuilding("SourceArt/Xingjian/Xingjian-Interior.glb",Gym,new Vector3(-84.75f,0,47));
        GenerateBuilding("SourceArt/Lakeside/Lakeside.glb",Lake,new Vector3(0,3.6f,241));
        AssetDatabase.SaveAssets();
        ConnectDistricts(scene);
        if (!EditorSceneManager.SaveScene(scene)) throw new IOException(ScenePath);
    }
}
