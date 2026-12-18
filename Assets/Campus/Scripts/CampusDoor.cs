using System;
using UnityEngine;

// 门根的 +Z 指向开门侧，原点在门槛中心。各扇共用同一进度，允许中途反向。
public sealed class CampusDoor : MonoBehaviour
{
    [Serializable]
    public struct Leaf
    {
        public BoxCollider panel;
        public Vector3 closed, opened;
        public float angle;
    }

    public Leaf[] leaves;
    public float width, height, seconds;
    public bool startOpen;
    public bool TargetOpen { get; private set; }
    public bool Blocked { get; private set; }
    public float Progress { get; private set; }
    CharacterController player;

    void Awake()
    {
        Place(startOpen);
    }

    public void Place(bool open)
    {
        TargetOpen = open;
        Progress = open ? 1 : 0;
        SetPose(Progress);
        enabled = Blocked = false;
    }

    public void Toggle(CharacterController actor)
    {
        player = actor;
        TargetOpen = !TargetOpen;
        Blocked = false;
        enabled = true;
    }

    static Quaternion Angle(Leaf leaf, float t) => Quaternion.Euler(0, leaf.angle*t, 0);

    void SetPose(float t)
    {
        foreach (var leaf in leaves)
            leaf.panel.transform.SetLocalPositionAndRotation(
                Vector3.Lerp(leaf.closed,leaf.opened,t),Angle(leaf,t));
    }

    // Project the vertical player capsule onto each proposed leaf in the XZ plane.
    // Stop before contact, including when the character walks into an opening door.
    bool Occupied(float t)
    {
        if (!player || !player.enabled) return false;
        var p = transform.InverseTransformPoint(player.transform.TransformPoint(player.center));
        if (p.y-player.height*.5f > height || p.y+player.height*.5f < 0) return false;
        float clearance = player.radius + .035f;
        foreach (var leaf in leaves)
        {
            Vector3 TestPoint(float time) => Quaternion.Inverse(Angle(leaf,time)) *
                (p-Vector3.Lerp(leaf.closed,leaf.opened,time))-leaf.panel.center;
            var half = leaf.panel.size*.5f;
            float Distance(Vector3 point)
            {
                float dx = Mathf.Max(Mathf.Abs(point.x)-half.x,0);
                float dz = Mathf.Max(Mathf.Abs(point.z)-half.z,0);
                return dx*dx+dz*dz;
            }
            float next = Distance(TestPoint(t));
            if (next < clearance*clearance && next <= Distance(TestPoint(Mathf.SmoothStep(0,1,Progress))))
                return true;
        }
        return false;
    }

    void Update()
    {
        float goal = TargetOpen ? 1 : 0;
        // Small substeps prevent fast gates from skipping over the player at low FPS.
        float remaining = Mathf.Min(.12f,Time.deltaTime);
        while (remaining > 0 && Progress != goal)
        {
            float dt = Mathf.Min(remaining,1f/90f);
            remaining -= dt;
            float next = Mathf.MoveTowards(Progress,goal,dt/seconds);
            float t = Mathf.SmoothStep(0,1,next);
            Blocked = Occupied(t);
            if (Blocked) return;
            Progress = next;
            SetPose(t);
        }
        if (Progress == goal) enabled = false;
    }
}
