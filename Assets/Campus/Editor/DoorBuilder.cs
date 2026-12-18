using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

public static partial class CampusBuilder
{
    const string DoorsRoot = "Assets/Campus/Doors";
    const string DoorData = "Assets/Campus/Editor/DoorLayout.json";
    const string DoorGroup = "07 交互门";
    #pragma warning disable CS0649
    [Serializable] class DoorPlan { public DoorBatch[] batches; }
    [Serializable] class DoorBatch { public DoorSpec[] doors; public LeafCut[] cuts; }
    [Serializable] class LeafCut
    {
        public string part, mat;
        public float x,y,z,w,h,d;
        public Bounds Bounds => new(new Vector3(x,y,z),new Vector3(w,h,d));
    }
    [Serializable] class DoorSpec
    {
        public string label,style,mode;
        public float x,y,z,yaw,width,height,pocket,travel;
        public bool open;
        public int corner;
        public Vector3 Position => new(x,y,z);
        public Quaternion Facing => Quaternion.Euler(0,yaw,0);
        public bool Booth => label.Contains("门卫");
        public Bounds Opening
        {
            get
            {
                var size = Facing * new Vector3(width-.012f,height,pocket+.33f);
                return new Bounds(Position + Facing*new Vector3(0,height/2+.002f,(pocket-.33f)/2),
                    new Vector3(Mathf.Abs(size.x),size.y,Mathf.Abs(size.z)));
            }
        }
    }
    #pragma warning restore CS0649

    // Reusable coloured meshes for leaf, hardware and optional shallow reveals.
    sealed class DoorGeometry
    {
        readonly Dictionary<Material,List<Vector3[]>> groups = new();
        public void Box(Material material, float x,float y,float z,float w,float h,float d)
        {
            if (!groups.TryGetValue(material,out var faces)) groups[material]=faces=new();
            Vector3 V(int i,int j,int k) => new(x+i*w*.5f,y+j*h*.5f,z+k*d*.5f);
            for (int s=-1;s<=1;s+=2)
            {
                faces.Add(new[]{V(s,-s,-1),V(s,s,-1),V(s,s,1),V(s,-s,1)});
                faces.Add(new[]{V(-1,s,-s),V(-1,s,s),V(1,s,s),V(1,s,-s)});
                faces.Add(new[]{V(-s,-1,s),V(s,-1,s),V(s,1,s),V(-s,1,s)});
            }
        }
        public Geometry Build()
        {
            var g=new Geometry();
            foreach (var entry in groups)
            {
                g.Surface(entry.Key);
                foreach (var points in entry.Value) g.Face(points);
            }
            return g;
        }
    }

    sealed class DoorFactory
    {
        readonly Dictionary<string,(Mesh mesh,Material[] materials)> cache = new();
        readonly Material wood, trim, metal, edge, glass, white, floor;
        public DoorFactory()
        {
            Material Shared(string key) => AssetDatabase.LoadAssetAtPath<Material>($"{Materials}/{key}.mat")
                ?? throw new FileNotFoundException(key);
            wood=Shared("RmOak"); trim=Shared("RmWalnut"); metal=Shared("YhMetal");
            edge=Shared("GateEdge"); white=Shared("YhStone"); floor=Shared("Granite");
            glass=AssetDatabase.LoadAssetAtPath<Material>($"{DistrictRoot}/{Lake}/材质/clear.mat");
            if (!glass) throw new FileNotFoundException("clear.mat");
        }

        void Attach(GameObject go,string key,Action<DoorGeometry> build)
        {
            if (!cache.TryGetValue(key,out var saved))
            {
                var b=new DoorGeometry();
                build(b);
                var g=b.Build();
                saved=(g.Save(key,DoorsRoot+"/门扇"),g.slots.ToArray());
                cache.Add(key,saved);
            }
            go.AddComponent<MeshFilter>().sharedMesh=saved.mesh;
            go.AddComponent<MeshRenderer>().sharedMaterials=saved.materials;
        }

        static BoxCollider Collider(GameObject go,Vector3 center,Vector3 size)
        {
            var box=go.AddComponent<BoxCollider>();
            box.center=center;
            box.size=size;
            return box;
        }

        void Surround(GameObject root,DoorSpec spec)
        {
            float w=spec.width,h=spec.height,d=spec.pocket;
            var border=spec.style=="wood"?trim:edge;
            Attach(root,$"Frame_{spec.style}_{w:F4}_{h:F3}_{d:F3}_{spec.corner}",b=>{
                foreach (int side in new[]{-1,1})
                {
                    b.Box(border,side*w/2,h/2,-.024f,.048f,h,.126f);
                    float depth=spec.corner==side?d-w:d;
                    b.Box(white,side*(w/2+.02f),h/2,depth/2,.058f,h,depth+.02f);
                    b.Box(trim,side*(w/2-.012f),.055f,depth/2,.018f,.11f,depth);
                }
                b.Box(border,0,h,-.03f,w+.048f,.066f,.115f);
                b.Box(floor,0,-.023f,d/2,w,.05f,d);
                b.Box(white,0,h+.025f,d/2,w,.05f,d);
                if (!spec.Booth) b.Box(white,0,h/2,d,w,h,.04f);
            });
            foreach (int side in new[]{-1,1})
                {
                float depth=spec.corner==side?d-w:d;
                Collider(root,new Vector3(side*w/2,h/2,depth/2),new Vector3(.035f,h,depth));
            }
            Collider(root,new Vector3(0,-.025f,d/2),new Vector3(w,.05f,d));
            if (!spec.Booth) Collider(root,new Vector3(0,h/2,d),new Vector3(w,h,.04f));
        }

        void Panel(DoorGeometry b,string style,bool gate,float width,float height,int direction)
        {
            float w=width-.014f,h=height-.027f,c=direction*width/2;
            var main=style=="wood"?wood:edge;
            if (gate)
            {
                foreach(float y in new[]{.17f,h-.06f}) b.Box(edge,c,y,0,w,.108f,.105f);
                int n=Mathf.CeilToInt(w/.16f);
                for(int i=0;i<=n;i++)
                    b.Box(edge,c+(w-.06f)*(i/(float)n-.5f),h*.5f,0,.049f,h-.10f,.063f);
                b.Box(metal,c+direction*(w/2-.06f),h/2,0,.09f,h,.11f);
                return;
            }
            float bottom=style=="glass"?.17f:1.39f, top=style=="glass"?h-.09f:h-.17f;
            float rim=style=="glass"?.068f:w*.16f;
            if (style=="metal")
                b.Box(metal,c,h/2+.016f,0,w,h,.052f);
            else
            {
                b.Box(main,c,bottom/2+.015f,0,w,bottom,.058f);
                b.Box(main,c,(top+h)/2+.015f,0,w,h-top,.058f);
                foreach(int s in new[]{-1,1})
                    b.Box(main,c+s*(w-rim)/2,(bottom+top)/2+.015f,0,rim,top-bottom,.058f);
                b.Box(glass,c,(bottom+top)/2+.015f,0,w-2*rim,top-bottom,.014f);
                if (style=="glass" && w>1.65f)
                    b.Box(edge,c,(bottom+top)/2,0,.05f,top-bottom,.043f);
            }
            b.Box(style=="wood"?trim:edge,c,.078f,0,w,.092f,.064f);
            foreach(int side in new[]{-1,1})
            {
                float x=c+direction*(w/2-Mathf.Min(.124f,w*.22f));
                if(style=="glass")
                {
                    foreach(float y in new[]{.86f,1.43f}) b.Box(metal,x,y,.061f*side,.037f,.039f,.085f);
                    b.Box(metal,x,1.145f,.102f*side,.037f,.638f,.039f);
                }
                else
                {
                    b.Box(edge,x,1.04f,.035f*side,.058f,.19f,.027f);
                    b.Box(metal,x,1.07f,.06f*side,.034f,.035f,.065f);
                    b.Box(metal,x-.067f*direction,1.07f,.091f*side,.162f,.031f,.035f);
                }
            }
        }

        public void Make(Transform parent, DoorSpec spec)
        {
            var root=new GameObject(spec.label);
            root.transform.SetParent(parent,false);
            root.transform.SetPositionAndRotation(spec.Position,spec.Facing);
            var door=root.AddComponent<CampusDoor>();
            door.width=spec.width;
            door.height=spec.height;
            door.startOpen=spec.open;
            bool gate=spec.mode.StartsWith("gate",StringComparison.Ordinal);
            bool slide=spec.mode=="slide";
            bool pair=spec.mode is "double" or "slide" or "gate";
            door.seconds=gate?2.1f:slide?.88f:.54f;
            if(spec.pocket>0) Surround(root,spec);
            var leaves=new List<CampusDoor.Leaf>();
            int sections=gate?3:1;
            float w=spec.width/((pair?2:1)*sections);
            for(int side=-1;side<=1;side+=2)
            {
                if(!pair && side!=(spec.mode is "left" or "gateLeft"?-1:1)) continue;
                for(int i=0;i<sections;i++)
                {
                    float x=side*(spec.width/2-i*w);
                    float z=gate?(i-1)*.157f:slide?(spec.pocket>0?-.145f:-.068f):0;
                    var closed=new Vector3(x,0,z);
                    float distance=gate?i*(w-.14f):slide?(spec.travel>0?spec.travel:w):0;
                    var go=new GameObject((side<0?"左扇":"右扇")+(gate?(i+1).ToString():""));
                    go.transform.SetParent(root.transform,false);
                    Attach(go,$"{(gate?"gate":spec.style)}_{w:F4}_{spec.height:F3}_{side}",
                        b=>Panel(b,spec.style,gate,w,spec.height,-side));
                    var panel=Collider(go,new Vector3(-side*w/2,spec.height/2,0),
                        new Vector3(w+.001f,spec.height-.018f,gate?.11f:.064f));
                    leaves.Add(new CampusDoor.Leaf { panel=panel,closed=closed,
                        opened=closed+Vector3.right*(side*distance),angle=gate||slide?0:side*90 });
                }
            }
            door.leaves=leaves.ToArray();
            door.Place(spec.open);
        }
    }

    [MenuItem("育辉校园/更新交互门")]
    public static void ImportDoors()
    {
        if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        var scene=EditorSceneManager.OpenScene(ScenePath,OpenSceneMode.Single);
        ConnectDoors(scene);
        AssetDatabase.SaveAssets();
        if (!EditorSceneManager.SaveScene(scene)) throw new IOException(ScenePath);
    }

    static void ConnectDoors(Scene scene)
    {
        var plan=JsonUtility.FromJson<DoorPlan>(File.ReadAllText(DoorData));
        Directory.CreateDirectory(DoorsRoot+"/门扇");
        Directory.CreateDirectory(DoorsRoot+"/门洞");
        AssetDatabase.Refresh();
        var campus=scene.GetRootGameObjects().Single(o=>o.name==HyCampus).transform;
        var previous=campus.Find(DoorGroup);
        if(previous) Object.DestroyImmediate(previous.gameObject);
        var group=new GameObject(DoorGroup).transform;
        group.SetParent(campus,false);
        var factory=new DoorFactory();
        AssetDatabase.StartAssetEditing();
        try
        {
            CutDoors(campus,group,plan);
            var buildings=new Dictionary<string,Transform>();
            foreach(var batch in plan.batches)
            foreach(var door in batch.doors)
            {
                var key=door.label.Split('·')[0];
                if (!buildings.TryGetValue(key,out var floor))
                {
                    floor=new GameObject(key+" · 交互门").transform;
                    floor.SetParent(group,false);
                    buildings.Add(key,floor);
                }
                factory.Make(floor,door);
            }
        }
        finally { AssetDatabase.StopAssetEditing(); }
        var player=scene.GetRootGameObjects().Single(o=>o.name=="校园漫游");
        if(!player.TryGetComponent<DoorInteraction>(out _)) player.AddComponent<DoorInteraction>();
        EditorSceneManager.MarkSceneDirty(scene);
    }
}

