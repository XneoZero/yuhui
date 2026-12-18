using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

[RequireComponent(typeof(CharacterController))]
public sealed class DoorInteraction : MonoBehaviour
{
    const float Reach = 3.4f;
    CampusDoor[] doors;
    CampusDoor focus;
    CharacterController player;
    Camera view;
    GUIStyle prompt;
    Font font;
    bool captured;

    void Start()
    {
        player = GetComponent<CharacterController>();
        view = GetComponentInChildren<Camera>();
        doors = FindObjectsByType<CampusDoor>();
    }

    // Closed leaves, open leaves and the empty doorway are all valid targets.
    // A solid wall in front of the threshold takes precedence.
    public CampusDoor Target(Ray ray)
    {
        float nearest = Reach;
        CampusDoor result = null;
        if (Physics.Raycast(ray,out var hit,Reach,Physics.DefaultRaycastLayers,QueryTriggerInteraction.Ignore))
        {
            nearest = hit.distance;
            result = hit.collider.GetComponentInParent<CampusDoor>();
        }
        foreach (var door in doors)
        {
            if (!door || !door.gameObject.activeInHierarchy) continue;
            var tr = door.transform;
            float range = Reach+door.width*.5f+2;
            if ((tr.position-ray.origin).sqrMagnitude > range*range) continue;
            Vector3 origin = tr.InverseTransformPoint(ray.origin);
            Vector3 dir = tr.InverseTransformDirection(ray.direction);
            if (Mathf.Abs(dir.z)<.12f) continue;
            float distance = -origin.z/dir.z;
            if (distance < 0 || distance >= nearest) continue;
            Vector3 point = origin+dir*distance;
            if (point.y<0 || point.y>door.height || Mathf.Abs(point.x)>door.width*.5f) continue;
            nearest = distance;
            result = door;
        }
        return result;
    }

    void LateUpdate()
    {
        bool active = Application.isFocused && Cursor.lockState == CursorLockMode.Locked && !view.orthographic;
        focus = active ? Target(new Ray(view.transform.position,view.transform.forward)) : null;
        if (captured && focus)
        {
#if ENABLE_INPUT_SYSTEM
            bool use = Keyboard.current?.eKey.wasPressedThisFrame == true ||
                       Mouse.current?.leftButton.wasPressedThisFrame == true;
#else
            bool use = Input.GetKeyDown(KeyCode.E) || Input.GetMouseButtonDown(0);
#endif
            if (use) focus.Toggle(player);
        }
        captured = active;
    }

    void OnGUI()
    {
        if (!focus || Event.current.type != EventType.Repaint) return;
        if (prompt == null)
        {
            font = Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei UI","Microsoft YaHei","PingFang SC","Arial"},18);
            prompt = new GUIStyle(GUI.skin.label) { font=font, alignment=TextAnchor.MiddleCenter, fontSize=18 };
            prompt.normal.textColor = Color.white;
        }
        string action = focus.Blocked ? "请让开门扇" : (focus.TargetOpen ? "关门" : "开门");
        string text = $"E  /  左键    {action}    ·    {focus.name}";
        float w = Mathf.Min(Screen.width-20,prompt.CalcSize(new GUIContent(text)).x+38);
        Rect rect = new Rect((Screen.width-w)*.5f,Screen.height*.75f,w,42);
        var color = GUI.color;
        GUI.color = new Color(.04f,.10f,.12f,.87f);
        GUI.DrawTexture(rect,Texture2D.whiteTexture);
        GUI.color = new Color(.94f,.76f,.42f);
        GUI.DrawTexture(new Rect(rect.x,rect.y,4,42),Texture2D.whiteTexture);
        GUI.DrawTexture(new Rect(Screen.width*.5f-2,Screen.height*.5f-2,5,5),Texture2D.whiteTexture);
        GUI.color = color;
        GUI.Label(rect,text,prompt);
    }

    void OnDestroy()
    {
        if (font) Destroy(font);
    }
}
