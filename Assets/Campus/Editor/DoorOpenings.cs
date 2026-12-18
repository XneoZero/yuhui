using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

public static partial class CampusBuilder
{
    const string DoorMeshDir = DoorsRoot + "/门洞/";

    // Keep source meshes intact. Generated filenames point back to their original
    // mesh GUID, so repeated imports always start with uncut geometry.
    static Mesh SourceMesh(Mesh mesh)
    {
        string path=AssetDatabase.GetAssetPath(mesh);
        if (!path.StartsWith(DoorMeshDir,StringComparison.Ordinal)) return mesh;
        var source=AssetDatabase.GUIDToAssetPath(Path.GetFileNameWithoutExtension(path));
        return AssetDatabase.LoadAssetAtPath<Mesh>(source);
    }

    static void CutDoors(Transform campus,Transform group,DoorPlan plan)
    {
        var replacements=new GameObject("门洞墙体碰撞").transform;
        replacements.SetParent(group,false);
        var specs=plan.batches[0];
        var boxes=specs.doors.Where(d=>d.pocket>0).Select(d=>d.Opening).ToArray();
        var cuts=specs.cuts.Where(c=>string.IsNullOrEmpty(c.mat)).Select(c=>c.Bounds).ToArray();
        foreach (var box in campus.GetComponentsInChildren<BoxCollider>())
        {
            if (Quaternion.Angle(box.transform.rotation,Quaternion.identity)>.001f) continue;
            var bounds=new Bounds(box.transform.TransformPoint(box.center),box.size);
            bool remove=cuts.Any(c=>c.Contains(bounds.min)&&c.Contains(bounds.max));
            if(!remove && !boxes.Any(b=>b.Intersects(bounds))) continue;
            if(box.enabled)
            {
                box.enabled=false;
                PrefabUtility.RecordPrefabInstancePropertyModifications(box);
            }
            if(remove) continue;
            var parts=new List<Bounds>{bounds};
            foreach(var opening in boxes)
            {
                if (!opening.Intersects(bounds)) continue;
                var next=new List<Bounds>();
                foreach(var part in parts) SubtractBox(part,opening,next);
                parts=next;
            }
            foreach(var part in parts)
            {
                var b=replacements.gameObject.AddComponent<BoxCollider>();
                b.center=part.center;
                b.size=part.size;
            }
        }

        foreach(var mf in campus.GetComponentsInChildren<MeshFilter>())
        {
            // A prefab reimport can remap equal child names between the two
            // mirrored residences. Never use the other wing's mesh override.
            var original=PrefabUtility.GetCorrespondingObjectFromSource(mf);
            var src=original ? original.sharedMesh : SourceMesh(mf.sharedMesh);
            var path=AssetDatabase.GetAssetPath(src);
            int batch=path.StartsWith(AcRoot+"/")?1:path.StartsWith(HyRoot+"/")?2:
                path.StartsWith(DistrictRoot+"/"+Gym+"/") || path.StartsWith(DistrictRoot+"/"+Lake+"/")?3:0;
            var t=mf.transform;
            var edits=plan.batches[batch];
            var mc=mf.GetComponent<MeshCollider>();
            var originalCollider=mc?PrefabUtility.GetCorrespondingObjectFromSource(mc):null;
            var collision=originalCollider?originalCollider.sharedMesh:mc?SourceMesh(mc.sharedMesh):null;
            Bounds bounds=src.bounds;
            if (collision) bounds.Encapsulate(collision.bounds);
            bounds.center+=t.position;
            var strip=edits.cuts.Where(c=>(string.IsNullOrEmpty(c.part)||mf.name.Contains(c.part))
                && c.Bounds.Intersects(bounds)).ToArray();
            var openings=batch==0 || (batch==3 && mf.name.Contains("楼板与宿舍体块"))
                ? edits.doors.Where(d=>d.pocket>0 && bounds.Intersects(d.Opening)).Select(d=>d.Opening).ToArray()
                : Array.Empty<Bounds>();
            if (strip.Length==0 && openings.Length==0 && mf.sharedMesh==src) continue;
            if(Quaternion.Angle(t.rotation,Quaternion.identity)>.001f || t.lossyScale!=Vector3.one)
                throw new InvalidDataException("非平移门洞网格 "+mf.name);
            mf.sharedMesh=TrimDoorMesh(src,t.position,mf.GetComponent<MeshRenderer>().sharedMaterials,strip,openings);
            PrefabUtility.RecordPrefabInstancePropertyModifications(mf);
            if (mc)
            {
                mc.sharedMesh=collision==src?mf.sharedMesh:TrimDoorMesh(collision,t.position,null,strip,openings);
                PrefabUtility.RecordPrefabInstancePropertyModifications(mc);
            }
        }
    }

    static void SubtractBox(Bounds input,Bounds cut,List<Bounds> output)
    {
        if(!input.Intersects(cut)) { output.Add(input); return; }
        var a=input.min;
        var b=input.max;
        for (int i=0;i<3;i++)
        {
            if(a[i]<cut.min[i])
            {
                var c=b;
                c[i]=cut.min[i];
                if(c[i]-a[i]>.001f) output.Add(new Bounds((a+c)/2,c-a));
                a[i]=c[i];
            }
            if(b[i]>cut.max[i])
            {
                var c=a;
                c[i]=cut.max[i];
                if(b[i]-c[i]>.001f) output.Add(new Bounds((b+c)/2,b-c));
                b[i]=c[i];
            }
        }
    }

    static Mesh TrimDoorMesh(Mesh src,Vector3 offset, Material[] mats,LeafCut[] strips,Bounds[] openings)
    {
        var vertices=src.vertices;
        var data=new List<Vector3>(vertices);
        var triangles=new List<int>[src.subMeshCount];
        bool changed=false;
        for (int slot=0;slot<src.subMeshCount;slot++)
        {
            string mat=mats==null?"":mats[slot].name;
            var cuts=strips.Where(c=>string.IsNullOrEmpty(c.mat) || mat.Contains(c.mat)).Select(c=>c.Bounds).ToArray();
            var indices=src.GetTriangles(slot);
            var result=triangles[slot]=new List<int>(indices.Length);
            for(int i=0;i<indices.Length;i+=3)
            {
                var a=vertices[indices[i]]+offset;
                var b=vertices[indices[i+1]]+offset;
                var c=vertices[indices[i+2]]+offset;
                bool remove=false;
                foreach(var cut in cuts)
                    if (cut.Contains(a)&&cut.Contains(b)&&cut.Contains(c)) { remove=true; break; }
                if (remove) { changed=true; continue; }

                List<List<Vector3>> polygons=null;
                if (openings.Length>0)
                {
                    Bounds tri=new Bounds(a,Vector3.zero);
                    tri.Encapsulate(b);
                    tri.Encapsulate(c);
                    foreach(var opening in openings)
                    {
                        if (!opening.Intersects(tri)) continue;
                        polygons ??= new List<List<Vector3>>{new(){a,b,c}};
                        var next=new List<List<Vector3>>();
                        foreach(var poly in polygons) SubtractOpening(poly,opening,next);
                        polygons=next;
                    }
                }
                if (polygons==null)
                {
                    result.Add(indices[i]);
                    result.Add(indices[i+1]);
                    result.Add(indices[i+2]);
                    continue;
                }
                changed=true;
                foreach(var poly in polygons)
                {
                    int start=data.Count;
                    foreach(var v in poly) data.Add(v-offset);
                    for (int j=2;j<poly.Count;j++)
                    {
                        if(Vector3.Cross(poly[j-1]-poly[0],poly[j]-poly[0]).sqrMagnitude<1e-13f) continue;
                        result.Add(start); result.Add(start+j-1); result.Add(start+j);
                    }
                }
            }
        }
        if(!changed) return src;
        string path=DoorMeshDir+AssetDatabase.AssetPathToGUID(AssetDatabase.GetAssetPath(src))+".asset";
        var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);
        bool fresh=!mesh;
        if (fresh) mesh=new Mesh { name=src.name+" · 门洞" };
        else mesh.Clear();
        mesh.indexFormat=data.Count>65535?IndexFormat.UInt32:IndexFormat.UInt16;
        mesh.SetVertices(data);
        mesh.subMeshCount=triangles.Length;
        for (int i=0;i<triangles.Length;i++) mesh.SetTriangles(triangles[i],i,false);
        if (mats!=null)
        {
            if(data.Count==vertices.Length) mesh.normals=src.normals;
            else mesh.RecalculateNormals();
        }
        mesh.RecalculateBounds();
        if(fresh) AssetDatabase.CreateAsset(mesh,path);
        else EditorUtility.SetDirty(mesh);
        return mesh;
    }

    // Emit only the outside half at each plane. The remaining polygon is
    // entirely inside the opening after the sixth plane and can be discarded.
    static void SubtractOpening(List<Vector3> poly,Bounds opening,List<List<Vector3>> output)
    {
        for(int axis=0;axis<3;axis++)
        for(int sign=-1;sign<=1;sign+=2)
        {
            float edge=sign<0?opening.min[axis]:opening.max[axis];
            var outside=new List<Vector3>();
            var inside=new List<Vector3>();
            var a=poly[^1];
            float da=(a[axis]-edge)*sign;
            foreach(var b in poly)
            {
                float db=(b[axis]-edge)*sign;
                if (da*db<0)
                {
                    var cross=Vector3.Lerp(a,b,da/(da-db));
                    outside.Add(cross); inside.Add(cross);
                }
                if (db>=0) outside.Add(b);
                if (db<=0) inside.Add(b);
                a=b; da=db;
            }
            if (outside.Count>=3) output.Add(outside);
            if (inside.Count<3 || poly.All(p=>p[axis]==edge)) return;
            poly=inside;
        }
    }
}

