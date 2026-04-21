# CoppeliaSim integration

## What this does

The backend returns **simulation hints** (color tint, speed factors). This folder connects those hints to **CoppeliaSim 4.x** using the **ZMQ Remote API**.

## Scene setup (minimal)

1. Open CoppeliaSim and create a **cuboid** (or import a humanoid; cuboid is enough for the demo).
2. Rename the shape to **`Twin`** (exact name).
3. Optional: add a **revolute joint** named **`TwinJoint`** with a simple motor loop so rotation is visible.
4. Add the script `coppelia_scripts/child_script.lua` as a **threaded child script** to the model.
5. Enable the **ZMQ Remote API** server (default port often **23000**; check CoppeliaSim preferences).

## Python client

```bash
pip install -r simulation/requirements.txt
cd simulation
python coppelia_remote_client.py --host 127.0.0.1 --port 23000 --dosha Pitta
```

The client:

- Sets a string signal `twin_speed` read by the Lua script.
- Sets **ambient/diffuse color** on `Twin` (Vata: cool, Pitta: warm, Kapha: muted green).
- If `TwinJoint` exists, sets joint target velocity.

## Troubleshooting

- **Import error:** install `coppeliasim-zmq-remote-api-client` (provides the `zmqRemoteApi` module used by the client).
- **Object not found:** ensure the shape is named `Twin` in the scene tree.
- **No motion:** add `TwinJoint` or rely on your own animation; the Lua script only scales velocity if the joint exists.
