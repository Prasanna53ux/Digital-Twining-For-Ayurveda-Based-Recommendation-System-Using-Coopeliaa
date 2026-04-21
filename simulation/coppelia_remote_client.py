"""
Connect to CoppeliaSim via ZMQ Remote API and apply digital-twin parameters from /api/predict.

Prerequisites:
  1. CoppeliaSim 4.x with a scene containing a visible shape named 'Twin' (or set TWIN_OBJECT_NAME).
  2. Add a threaded Lua script in CoppeliaSim (see simulation/coppelia_scripts/child_script.lua).
  3. pip install -r simulation/requirements.txt

Run CoppeliaSim, open your scene, start simulation, then:
  python coppelia_remote_client.py --host 127.0.0.1 --port 23000 --dosha Pitta
"""
from __future__ import annotations

import argparse
import sys


def apply_dosha(client, dosha: str) -> None:
    d = dosha.strip().lower()
    if d == "vata":
        speed, rgb = 1.35, (0.85, 0.92, 1.0)
    elif d == "pitta":
        speed, rgb = 1.0, (1.0, 0.55, 0.45)
    elif d == "kapha":
        speed, rgb = 0.65, (0.75, 0.88, 0.78)
    else:
        speed, rgb = 1.0, (1.0, 1.0, 1.0)

    sim = client.require("sim")
    # Lua child script can read this to scale joint velocity
    sim.setStringSignal("twin_speed", str(speed))

    name = getattr(client, "_twin_name", "Twin")
    h = -1
    for path in (f"/{name}", name):
        try:
            h = sim.getObject(path)
            if h != -1:
                break
        except Exception:
            continue
    if h == -1:
        try:
            h = sim.getObjectHandle(name)
        except Exception:
            print(
                f"Could not find object '{name}'. Create a cuboid named Twin in the scene.",
                file=sys.stderr,
            )
            return

    sim.setShapeColor(h, None, sim.colorcomponent_ambient_diffuse, list(rgb) + [1.0])

    try:
        jh = sim.getObjectHandle("TwinJoint")
        sim.setJointTargetVelocity(jh, 0.5 * speed)
    except Exception:
        pass

    print(f"Applied dosha={dosha}: speed_factor={speed}, rgb={rgb}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=23000)
    parser.add_argument("--dosha", default="Pitta", help="Vata, Pitta, or Kapha")
    args = parser.parse_args()

    try:
        from zmqRemoteApi import RemoteAPIClient  # type: ignore
    except ImportError:
        print(
            "Install CoppeliaSim ZMQ client (bundled with CoppeliaSim or via PyPI).\n"
            "Example: pip install coppeliasim-zmq-remote-api-client",
            file=sys.stderr,
        )
        sys.exit(1)

    client = RemoteAPIClient(args.host, args.port)
    client._twin_name = "Twin"
    apply_dosha(client, args.dosha)


if __name__ == "__main__":
    main()
