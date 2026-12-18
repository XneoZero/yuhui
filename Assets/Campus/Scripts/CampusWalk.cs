using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

[RequireComponent(typeof(CharacterController))]
public sealed class CampusWalk : MonoBehaviour
{
    [SerializeField, Min(0f)] float walkSpeed = 3.2f;
    [SerializeField, Min(0f)] float runSpeed = 8f;
    [SerializeField, Min(0f)] float lookSensitivity = 0.1f;

    CharacterController controller;
    Camera view;
    Transform eyes;
    Pose spawn, eyePose;
    float initialPitch;
    float pitch;
    float verticalSpeed;

    void Awake()
    {
        controller = GetComponent<CharacterController>();
        view = GetComponentInChildren<Camera>();
        eyes = view.transform;
        spawn = new Pose(transform.position, transform.rotation);
        initialPitch = pitch = Mathf.DeltaAngle(0f, eyes.localEulerAngles.x);
    }

    void Update()
    {
        if (!Application.isFocused)
            return;

#if ENABLE_INPUT_SYSTEM
        var mouse = Mouse.current;
        var keys = Keyboard.current;
        bool capture = mouse != null && mouse.leftButton.wasPressedThisFrame;
        bool release = keys != null && keys.escapeKey.wasPressedThisFrame;
        bool reset = keys != null && (keys.rKey.wasPressedThisFrame || keys.digit1Key.wasPressedThisFrame);
        bool field = keys != null && keys.digit2Key.wasPressedThisFrame;
        bool lake = keys != null && keys.digit3Key.wasPressedThisFrame;
        bool main = keys != null && keys.digit4Key.wasPressedThisFrame;
        bool map = keys != null && keys.tabKey.wasPressedThisFrame;
        bool running = keys != null && keys.shiftKey.isPressed;
        Vector2 look = mouse != null ? mouse.delta.ReadValue() : Vector2.zero;
        Vector2 move = keys == null ? Vector2.zero : new Vector2(
            keys.dKey.ReadValue() - keys.aKey.ReadValue(),
            keys.wKey.ReadValue() - keys.sKey.ReadValue());
#else
        bool capture = Input.GetMouseButtonDown(0);
        bool release = Input.GetKeyDown(KeyCode.Escape);
        bool reset = Input.GetKeyDown(KeyCode.R) || Input.GetKeyDown(KeyCode.Alpha1);
        bool field = Input.GetKeyDown(KeyCode.Alpha2);
        bool lake = Input.GetKeyDown(KeyCode.Alpha3);
        bool main = Input.GetKeyDown(KeyCode.Alpha4);
        bool map = Input.GetKeyDown(KeyCode.Tab);
        bool running = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
        // Compensate for the default legacy mouse axis sensitivity of 0.1.
        Vector2 look = new Vector2(Input.GetAxisRaw("Mouse X"), Input.GetAxisRaw("Mouse Y")) * 10f;
        Vector2 move = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical"));
#endif

        if (release)
        {
            Cursor.lockState = CursorLockMode.None;
            return;
        }
        if (Cursor.lockState != CursorLockMode.Locked)
        {
            if (capture)
                Cursor.lockState = CursorLockMode.Locked;
            return;
        }
        if (reset || field || lake || main)
        {
            if (view.orthographic) ToggleMap();
            if (field) Teleport(new Vector3(-164, .08f, 75), Quaternion.Euler(0, 90, 0), -8);
            else if (lake) Teleport(new Vector3(0, 1.88f, 206), Quaternion.identity, -6);
            else if (main) Teleport(new Vector3(0, .08f, 13), Quaternion.identity, -11);
            else Teleport(spawn.position, spawn.rotation, initialPitch);
            return;
        }
        if (map) ToggleMap();
#if ENABLE_INPUT_SYSTEM
        if (keys != null)
        {
            if (keys.digit5Key.wasPressedThisFrame) Go(0,7.5f,131,0,5);
            else if (keys.digit6Key.wasPressedThisFrame) Go(-89,.036f,65,160,-5);
            else if (keys.digit7Key.wasPressedThisFrame) Go(77.5f,1.85f,37.25f,0,-5);
            else if (keys.digit8Key.wasPressedThisFrame) Go(-68,0,171,0,-10);
            else if (keys.digit9Key.wasPressedThisFrame) Go(-241,6.6f,263,0,-10);
            else if (keys.digit0Key.wasPressedThisFrame) Go(109.95f,3.6f,285,180,-13);
            else if (keys.gKey.wasPressedThisFrame) Go(0,.78f,54.5f,0,-9);
            else if (keys.hKey.wasPressedThisFrame) Go(-11,.78f,56.17f,-90,-9);
            else if (keys.pKey.wasPressedThisFrame) Go(14.88f,11.5f,115.625f,-90,0);
            else if (keys.f2Key.wasPressedThisFrame) Go(-8,7.5f,68.6f,88,4);
            else if (keys.f3Key.wasPressedThisFrame) Go(-21.1f,11.5f,70.28f,90,3);
            else if (keys.f4Key.wasPressedThisFrame) Go(-21.1f,15.4f,70.28f,90,3);
            else if (keys.f5Key.wasPressedThisFrame) Go(-21.1f,19.3f,70.28f,90,3);
            else if (keys.mKey.wasPressedThisFrame) Go(9.1f,0,131.5f,90,0);
            else if (keys.yKey.wasPressedThisFrame) Go(-37.8f,7.5f,64,-90,6);
            else if (keys.nKey.wasPressedThisFrame) Go(-5,1.8f,205.8f,-90,0);
            else if (keys.bKey.wasPressedThisFrame) Go(-59,4.65f,43.4f,0,0);
            else if (keys.fKey.wasPressedThisFrame) Go(142,3.6f,245.45f,-86,2);
            else if (keys.lKey.wasPressedThisFrame) Go(6.5f,1.8f,206.8f,-25,-4);
            else if (keys.jKey.wasPressedThisFrame) Go(89,0,194,-90,0);
            else if (keys.kKey.wasPressedThisFrame) Go(-14.85f,6.85f,150.05f,-82,3);
            else if (keys.uKey.wasPressedThisFrame) Go(-193.5f,10.8f,254.3f,0,3);
            else if (keys.iKey.wasPressedThisFrame) Go(-76,4.67f,21.5f,0,0);
            else if (keys.oKey.wasPressedThisFrame) Go(-59,4.65f,34.6f,0,0);
            else if (keys.tKey.wasPressedThisFrame) Go(-39,0,29.4f,-90,-11);
            else if (keys.f6Key.wasPressedThisFrame) Go(0,3.6f,242,0,-3);
            else if (keys.f7Key.wasPressedThisFrame) Go(-30,3.61f,259,-43,-12);
            else if (keys.f8Key.wasPressedThisFrame) Go(30,3.61f,259,43,-12);
            else if (keys.vKey.wasPressedThisFrame) Go(-215,0,60,0,-3);
        }
#endif
        if (view.orthographic)
        {
            view.orthographicSize = Mathf.Max(190f, 266f / view.aspect);
            return;
        }

        // Mouse delta already covers the frame. Only movement uses deltaTime.
        transform.Rotate(0f, look.x * lookSensitivity, 0f);
        pitch = Mathf.Clamp(pitch - look.y * lookSensitivity, -85f, 85f);
        eyes.localRotation = Quaternion.Euler(pitch, 0f, 0f);

        move = Vector2.ClampMagnitude(move, 1f);
        Vector3 velocity = (transform.right * move.x + transform.forward * move.y)
                           * (running ? runSpeed : walkSpeed);
        verticalSpeed = controller.isGrounded ? -2f : verticalSpeed + Physics.gravity.y * Time.deltaTime;
        velocity.y = verticalSpeed;
        controller.Move(velocity * Time.deltaTime);
    }

    void Go(float x, float y, float z, float yaw, float angle)
    {
        if (view.orthographic) ToggleMap();
        Teleport(new Vector3(x,y+.08f,z), Quaternion.Euler(0,yaw,0), angle);
    }

    void Teleport(Vector3 position, Quaternion rotation, float angle)
    {
        controller.enabled = false;
        transform.SetPositionAndRotation(position, rotation);
        controller.enabled = true;
        pitch = angle;
        eyes.localRotation = Quaternion.Euler(pitch, 0f, 0f);
        verticalSpeed = 0f;
    }

    void ToggleMap()
    {
        view.orthographic = !view.orthographic;
        if (view.orthographic)
        {
            eyePose = new Pose(eyes.localPosition, eyes.localRotation);
            eyes.SetPositionAndRotation(new Vector3(-18, 112, 147), Quaternion.Euler(90, 0, 0));
        }
        else
        {
            eyes.SetLocalPositionAndRotation(eyePose.position, eyePose.rotation);
        }
    }

    void OnApplicationFocus(bool focused)
    {
        if (!focused)
            Cursor.lockState = CursorLockMode.None;
    }

    void OnDisable()
    {
        Cursor.lockState = CursorLockMode.None;
    }
}
