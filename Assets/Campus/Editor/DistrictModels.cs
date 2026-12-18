using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

// Reader for the two Blender exports in SourceArt. They contain only translated,
// static meshes, packed float3 positions/normals and indexed triangles.
public static partial class CampusBuilder
{
    const string DistrictRoot = "Assets/Campus/Districts";
    const string Gym = "行健体艺馆";
    const string Lake = "双苑与育心湖";

    #pragma warning disable CS0649
    [Serializable] class Glb
    {
        [Serializable] public class Extras { public string part; }
        [Serializable] public class Node
        {
            public Extras extras;
            public int mesh;
            public int[] children;
            public float[] translation, rotation, scale, matrix;
        }
        [Serializable] public class Attributes { public int POSITION, NORMAL; }
        [Serializable] public class Primitive { public Attributes attributes; public int indices, material; }
        [Serializable] public class Model { public Primitive[] primitives; }
        [Serializable] public class View { public int byteOffset, byteStride; }
        [Serializable] public class Accessor { public int bufferView, byteOffset, count, componentType; public string type; }
        [Serializable] public class Pbr { public float[] baseColorFactor; public float roughnessFactor, metallicFactor; }
        [Serializable] public class Strength { public float emissiveStrength; }
        [Serializable] public class Extensions { public Strength KHR_materials_emissive_strength; }
        [Serializable] public class Surface
        {
            public string name, alphaMode;
            public Pbr pbrMetallicRoughness;
            public float[] emissiveFactor;
            public Extensions extensions;
        }
        public Node[] nodes;
        public Model[] meshes;
        public Surface[] materials;
        public Accessor[] accessors;
        public View[] bufferViews;

        public static Glb Open(BinaryReader reader)
        {
            if (reader.ReadUInt32() != 0x46546c67 || reader.ReadInt32() != 2 ||
                reader.ReadInt32() != reader.BaseStream.Length) throw new InvalidDataException("GLB 2");
            int size = reader.ReadInt32();
            if (reader.ReadInt32() != 0x4e4f534a) throw new InvalidDataException("GLB JSON");
            var doc = JsonUtility.FromJson<Glb>(Encoding.UTF8.GetString(reader.ReadBytes(size)));
            int binSize = reader.ReadInt32();
            if (reader.ReadInt32() != 0x004e4942 || reader.BaseStream.Position + binSize != reader.BaseStream.Length)
                throw new InvalidDataException("GLB BIN");
            foreach (var view in doc.bufferViews) view.byteOffset += (int)reader.BaseStream.Position;
            foreach (var n in doc.nodes)
                if (n.scale?.Length > 0 || n.matrix?.Length > 0 || n.rotation?.Length > 0 ||
                    (n.children?.Length > 0 && n.translation?.Length > 0))
                    throw new InvalidDataException("请先在 Blender 应用变换 " + n.extras.part);
            return doc;
        }

        int Seek(BinaryReader reader, int index, bool vectors)
        {
            var a = accessors[index];
            var view = bufferViews[a.bufferView];
            if (view.byteStride != 0 || a.type != (vectors ? "VEC3" : "SCALAR")
                || a.componentType != (vectors ? 5126 : 5123))
                throw new InvalidDataException("不支持的 GLB 缓冲布局 " + index);
            reader.BaseStream.Position = view.byteOffset + a.byteOffset;
            return a.count;
        }

        public Mesh SaveMesh(BinaryReader reader, Node node, string path)
        {
            var surfaces = meshes[node.mesh].primitives;
            var positions = new List<Vector3>();
            var normals = new List<Vector3>();
            var triangles = new List<int[]>();
            // glTF +Z points south. Reverse winding after reflection so the
            // geometric normal and the transformed vertex normals agree.
            void Vectors(int index, List<Vector3> output)
            {
                int count = Seek(reader,index,true);
                for (int i = 0; i < count; i++)
                    output.Add(new Vector3(reader.ReadSingle(),reader.ReadSingle(),-reader.ReadSingle()));
            }
            foreach (var face in surfaces)
            {
                int start = positions.Count;
                Vectors(face.attributes.POSITION, positions);
                Vectors(face.attributes.NORMAL, normals);
                // The standalone north rail spans both stair exits. End it at
                // the inner stair posts so the visible and physical openings match.
                if (node.extras.part == "育心湖 / 北岸红砖回廊" && materials[face.material].name == "Rail")
                {
                    for (int i = start; i < positions.Count; i++)
                    {
                        var v = positions[i];
                        v.x = Mathf.Sign(v.x) * (4.21f + (Mathf.Abs(v.x)-4.21f) * (49.2f-4.21f)/(53.5f-4.21f));
                        positions[i] = v;
                    }
                }
                int[] indices = new int[Seek(reader,face.indices,false)];
                for (int i = 0; i < indices.Length; i++) indices[i] = start + reader.ReadUInt16();
                for (int i = 0; i < indices.Length; i += 3)
                    (indices[i+1],indices[i+2]) = (indices[i+2],indices[i+1]);
                triangles.Add(indices);
            }

            var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            bool fresh = !mesh;
            if (fresh) mesh = new Mesh { name = Path.GetFileNameWithoutExtension(path) };
            else mesh.Clear();
            mesh.indexFormat = positions.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16;
            mesh.SetVertices(positions);
            mesh.SetNormals(normals);
            mesh.subMeshCount = triangles.Count;
            for (int i = 0; i < triangles.Count; i++) mesh.SetTriangles(triangles[i],i,false);
            mesh.RecalculateBounds();
            if (fresh) AssetDatabase.CreateAsset(mesh,path);
            else EditorUtility.SetDirty(mesh);
            return mesh;
        }
    }
    #pragma warning restore CS0649

    static Material DistrictMaterial(Glb.Surface surface, string folder)
    {
        string path = $"{folder}/{surface.name}.mat";
        var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (mat) return mat;
        var pbr = surface.pbrMetallicRoughness;
        var rgba = pbr.baseColorFactor;
        var color = new Color(rgba[0],rgba[1],rgba[2],rgba[3]).gamma;
        mat = SwatchMaterial(new Swatch { key = surface.name, hex = "#" + ColorUtility.ToHtmlStringRGBA(color) }, folder);
        mat.SetFloat("_Smoothness", 1 - pbr.roughnessFactor);
        mat.SetFloat("_Metallic", pbr.metallicFactor);
        if (surface.alphaMode == "BLEND") TransparentGlass(mat);
        if (surface.emissiveFactor is { Length: 3 } e)
        {
            float strength = surface.extensions?.KHR_materials_emissive_strength?.emissiveStrength ?? 1;
            mat.EnableKeyword("_EMISSION");
            mat.SetColor("_EmissionColor", new Color(e[0],e[1],e[2]) * Mathf.Max(1,strength));
        }
        EditorUtility.SetDirty(mat);
        return mat;
    }

    static void GenerateBuilding(string source, string name, Vector3 origin)
    {
        using var reader = new BinaryReader(File.OpenRead(source));
        var doc = Glb.Open(reader);
        string folder = $"{DistrictRoot}/{name}";
        string palette = folder + "/材质";
        Directory.CreateDirectory(palette);
        var groups = doc.nodes.Where(n => !(n.children?.Length > 0))
            .GroupBy(n => n.extras.part.Split('/')[0].Trim()).ToArray();
        foreach (var group in groups) Directory.CreateDirectory($"{folder}/{group.Key}");
        AssetDatabase.Refresh();
        var root = new GameObject(name);
        root.transform.position = origin;
        try
        {
            var materials = doc.materials.Select(s => DistrictMaterial(s,palette)).ToArray();
            AssetDatabase.StartAssetEditing();
            try
            {
                foreach (var group in groups)
                {
                    var parent = new GameObject(group.Key).transform;
                    parent.SetParent(root.transform,false);
                    foreach (var n in group)
                    {
                        string label = n.extras.part.Split('/')[1].Trim();
                        string path = $"{folder}/{group.Key}/{label}.asset";
                        var go = new GameObject(label);
                        go.transform.SetParent(parent,false);
                        if (n.translation is { Length: 3 } t)
                            go.transform.localPosition = new Vector3(t[0],t[1],-t[2]);
                        var mesh = doc.SaveMesh(reader,n,path);
                        go.AddComponent<MeshFilter>().sharedMesh = mesh;
                        go.AddComponent<MeshRenderer>().sharedMaterials = doc.meshes[n.mesh].primitives
                            .Select(p => materials[p.material]).ToArray();
                        if (label != "水面" && label != "边线与投篮区")
                            go.AddComponent<MeshCollider>().sharedMesh = mesh;
                    }
                }
            }
            finally { AssetDatabase.StopAssetEditing(); }
            DistrictLights(root.transform);
            SaveDistrict(root);
        }
        finally { Object.DestroyImmediate(root); }
    }
}
