# AG3D

**AG3D** is a lightweight, zero-dependency 3D/2D camera-shifting game engine for Python. Built purely on Python's standard library (`math` + `tkinter`), AG3D lets you build real-time 3D scenes and smoothly shift between **3D Perspective** and **2D Orthographic** camera dimensions on the fly.

## Features
- **Zero External Dependencies:** Installs instantly and runs anywhere Python is installed.
- **Real-Time Dimension Shifting:** Smoothly morph between 3D perspective and 2D orthographic views via mouse or keyboard triggers.
- **Built-in 3D Primitives:** Spawn `Cube`, `Pyramid`, and `Diamond` meshes with custom positions, sizes, colors, and spin vectors.
- **Solid Shading & Wireframe Modes:** Depth-sorted polygon rendering (Painter's Algorithm) with instant wireframe toggling.
- **Full Camera Controls:** Free-fly 3D camera movement (`WASD`, `Q/E`, and `Arrow Keys`).

## Installation

```bash
pip install ag3d
```

## Quick Start

```python
import ag3d

ag3d.init(
    induction_Route="3D",
    when_function="Use_RightMouseButton",
    change_CameraInput="2D"
)

ag3d.add(ag3d.Cube(pos=(-2, 0, 0), color="#00ffaa"))
ag3d.add(ag3d.Pyramid(pos=(0, 0, 0), color="#ff5577"))
ag3d.add(ag3d.Diamond(pos=(2, 0, 0), color="#38bdf8"))

ag3d.run()
```

## Controls

| Input | Action |
| :--- | :--- |
| **Right Mouse Button** | Shift between 3D and 2D camera modes |
| **W / A / S / D** | Move camera forward, left, back, right |
| **Q / E** | Move camera down / up |
| **Arrow Keys** | Rotate camera pitch and yaw |
| **V** | Toggle Solid / Wireframe rendering |
| **G** | Toggle 3D floor grid |
| **Space** | Pause / resume object rotation |
| **R** | Reset camera position |

## Engine Variables
You can tweak engine behavior before calling `ag3d.run()`:
- `ag3d.engine.fov = 420.0` — Perspective field of view
- `ag3d.engine.ortho_scale = 85.0` — Zoom scale in 2D mode
- `ag3d.engine.smooth_shift = True` — Enable/disable smooth 3D-to-2D animation
- `ag3d.engine.wireframe = False` — Start in wireframe mode
- `ag3d.engine.move_speed = 0.12` — Camera movement speed
