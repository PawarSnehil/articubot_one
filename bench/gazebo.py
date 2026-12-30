"""Headless Gazebo Harmonic server using the ROS Jazzy vendor bindings."""

from pathlib import Path

import gz.sim8 as gz

world = Path(__file__).resolve().parents[1] / "worlds/bench.sdf"
cfg = gz.ServerConfig()
cfg.set_sdf_file(str(world))
server = gz.Server(cfg)
server.run(True, 0, False)
