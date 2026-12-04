import math
import time
import tkinter as tk

__version__ = "0.2.0"


class Mesh:
    def __init__(self, vertices, edges, faces, pos=(0, 0, 0), color="#00ffaa", spin=(0.01, 0.02, 0.0)):
        self.vertices = vertices
        self.edges = edges
        self.faces = faces
        self.x, self.y, self.z = pos
        self.color = color
        self.spin_x, self.spin_y, self.spin_z = spin
        self.rx = 0.0
        self.ry = 0.0
        self.rz = 0.0


def Cube(pos=(0, 0, 0), size=1.0, color="#00ffaa", spin=(0.01, 0.02, 0.0)):
    s = size / 2.0
    v = [
        (-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s),
        (-s, -s,  s), (s, -s,  s), (s, s,  s), (-s, s,  s)
    ]
    e = [
        (0,1), (1,2), (2,3), (3,0),
        (4,5), (5,6), (6,7), (7,4),
        (0,4), (1,5), (2,6), (3,7)
    ]
    f = [
        (0, 1, 2, 3), (5, 4, 7, 6),
        (4, 0, 3, 7), (1, 5, 6, 2),
        (3, 2, 6, 7), (4, 5, 1, 0)
    ]
    return Mesh(v, e, f, pos, color, spin)


def Pyramid(pos=(0, 0, 0), size=1.2, color="#ff5577", spin=(0.0, 0.025, 0.0)):
    s = size / 2.0
    v = [
        (-s, -s, -s), (s, -s, -s), (s, -s, s), (-s, -s, s),
        (0, s, 0)
    ]
    e = [
        (0,1), (1,2), (2,3), (3,0),
        (0,4), (1,4), (2,4), (3,4)
    ]
    f = [
        (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)
    ]
    return Mesh(v, e, f, pos, color, spin)


def Diamond(pos=(0, 0, 0), size=1.2, color="#38bdf8", spin=(0.015, 0.02, 0.01)):
    s = size / 2.0
    v = [
        (0, s, 0), (0, -s, 0),
        (-s, 0, 0), (s, 0, 0),
        (0, 0, -s), (0, 0, s)
    ]
    e = [
        (0,2), (0,3), (0,4), (0,5),
        (1,2), (1,3), (1,4), (1,5),
        (2,4), (4,3), (3,5), (5,2)
    ]
    f = [
        (0, 4, 2), (0, 3, 4), (0, 5, 3), (0, 2, 5),
        (1, 2, 4), (1, 4, 3), (1, 3, 5), (1, 5, 2)
    ]
    return Mesh(v, e, f, pos, color, spin)


def _shade_hex(hex_color, factor):
    hex_color = hex_color.lstrip("#")
    r = max(0, min(255, int(int(hex_color[0:2], 16) * factor)))
    g = max(0, min(255, int(int(hex_color[2:4], 16) * factor)))
    b = max(0, min(255, int(int(hex_color[4:6], 16) * factor)))
    return f"#{r:02x}{g:02x}{b:02x}"


class AG3DEngine:
    def __init__(self):
        # Public configuration variables
        self.induction_Route = "3D"
        self.when_function = "Use_RightMouseButton"
        self.change_CameraInput = "2D"
        self.mode = "3D"

        # Camera & World variables
        self.camera_x = 0.0
        self.camera_y = 0.0
        self.camera_z = -5.0
        self.yaw = 0.0
        self.pitch = 0.0
        self.fov = 420.0
        self.ortho_scale = 85.0
        self.blend = 1.0  # 1.0 = Full 3D, 0.0 = Full 2D
        self.smooth_shift = True

        # Engine state variables
        self.bg_color = "#0f111a"
        self.grid_color = "#1e2233"
        self.show_grid = True
        self.wireframe = False
        self.paused = False
        self.move_speed = 0.12
        self.rot_speed = 0.04
        self.fps = 60
        self.objects = []
        self._keys = set()

    def configure(self, induction_Route="3D", when_function="Use_RightMouseButton", change_CameraInput="2D"):
        self.induction_Route = induction_Route
        self.mode = induction_Route
        self.when_function = when_function
        self.change_CameraInput = change_CameraInput
        self.blend = 1.0 if induction_Route == "3D" else 0.0

    def add(self, obj):
        self.objects.append(obj)
        return obj

    def clear(self):
        self.objects.clear()

    def toggle_dimension(self):
        self.mode = self.change_CameraInput if self.mode == self.induction_Route else self.induction_Route

    def reset_camera(self):
        self.camera_x, self.camera_y, self.camera_z = 0.0, 0.0, -5.0
        self.yaw, self.pitch = 0.0, 0.0

    def _transform_point(self, x, y, z):
        # Translate relative to camera
        x -= self.camera_x
        y -= self.camera_y
        z -= self.camera_z

        # Camera Yaw (Y-axis)
        cx = x * math.cos(-self.yaw) - z * math.sin(-self.yaw)
        cz = x * math.sin(-self.yaw) + z * math.cos(-self.yaw)

        # Camera Pitch (X-axis)
        cy = y * math.cos(-self.pitch) - cz * math.sin(-self.pitch)
        cz = y * math.sin(-self.pitch) + cz * math.cos(-self.pitch)
        return cx, cy, cz

    def _project(self, x, y, z, width, height):
        # Perspective coordinates
        safe_z = max(0.2, z)
        persp_factor = self.fov / safe_z
        px = x * persp_factor + width / 2
        py = -y * persp_factor + height / 2

        # Orthographic 2D coordinates
        ox = x * self.ortho_scale + width / 2
        oy = -y * self.ortho_scale + height / 2

        # Smooth blend between 2D (0.0) and 3D (1.0)
        sx = ox + (px - ox) * self.blend
        sy = oy + (py - oy) * self.blend
        return sx, sy

    def _handle_input(self):
        forward_x = math.sin(self.yaw)
        forward_z = math.cos(self.yaw)
        right_x = math.cos(self.yaw)
        right_z = -math.sin(self.yaw)

        if "w" in self._keys:
            self.camera_x += forward_x * self.move_speed
            self.camera_z += forward_z * self.move_speed
        if "s" in self._keys:
            self.camera_x -= forward_x * self.move_speed
            self.camera_z -= forward_z * self.move_speed
        if "a" in self._keys:
            self.camera_x -= right_x * self.move_speed
            self.camera_z -= right_z * self.move_speed
        if "d" in self._keys:
            self.camera_x += right_x * self.move_speed
            self.camera_z += right_z * self.move_speed
        if "e" in self._keys:
            self.camera_y += self.move_speed
        if "q" in self._keys:
            self.camera_y -= self.move_speed
        if "Left" in self._keys:
            self.yaw -= self.rot_speed
        if "Right" in self._keys:
            self.yaw += self.rot_speed
        if "Up" in self._keys:
            self.pitch = max(-1.4, self.pitch - self.rot_speed)
        if "Down" in self._keys:
            self.pitch = min(1.4, self.pitch + self.rot_speed)

    def _draw_grid(self, canvas, width, height):
        if not self.show_grid:
            return
        size = 6
        y = -1.5
        for i in range(-size, size + 1):
            p1 = self._transform_point(i, y, -size)
            p2 = self._transform_point(i, y, size)
            if p1[2] > 0.2 and p2[2] > 0.2:
                x1, y1 = self._project(*p1, width, height)
                x2, y2 = self._project(*p2, width, height)
                canvas.create_line(x1, y1, x2, y2, fill=self.grid_color, width=1)

            p3 = self._transform_point(-size, y, i)
            p4 = self._transform_point(size, y, i)
            if p3[2] > 0.2 and p4[2] > 0.2:
                x3, y3 = self._project(*p3, width, height)
                x4, y4 = self._project(*p4, width, height)
                canvas.create_line(x3, y3, x4, y4, fill=self.grid_color, width=1)

    def run(self, width=960, height=640, title="AG3D Engine v0.2.0"):
        if not self.objects:
            self.add(Cube(pos=(-2.0, 0, 0), color="#00ffaa"))
            self.add(Pyramid(pos=(0.0, 0, 0), color="#ff5577"))
            self.add(Diamond(pos=(2.0, 0, 0), color="#38bdf8"))

        root = tk.Tk()
        root.title(title)
        root.resizable(False, False)

        canvas = tk.Canvas(root, width=width, height=height, bg=self.bg_color, highlightthickness=0)
        canvas.pack()

        def on_mouse(event):
            if self.when_function == "Use_RightMouseButton":
                self.toggle_dimension()

        def on_key_down(event):
            k = event.keysym
            self._keys.add(k.lower() if len(k) == 1 else k)
            if k.lower() == "v":
                self.wireframe = not self.wireframe
            elif k.lower() == "g":
                self.show_grid = not self.show_grid
            elif k.lower() == "r":
                self.reset_camera()
            elif k == "space":
                self.paused = not self.paused
            elif self.when_function == f"Use_{k}":
                self.toggle_dimension()

        def on_key_up(event):
            k = event.keysym
            self._keys.discard(k.lower() if len(k) == 1 else k)

        canvas.bind("<Button-3>", on_mouse)
        canvas.bind("<Button-2>", on_mouse)
        root.bind("<KeyPress>", on_key_down)
        root.bind("<KeyRelease>", on_key_up)

        last_time = time.time()

        def update():
            nonlocal last_time
            now = time.time()
            dt = max(0.001, now - last_time)
            last_time = now
            self.fps = int(1.0 / dt)

            self._handle_input()

            # Smoothly animate 3D <-> 2D blend
            target_blend = 1.0 if self.mode == "3D" else 0.0
            if self.smooth_shift:
                self.blend += (target_blend - self.blend) * 0.18
            else:
                self.blend = target_blend

            canvas.delete("all")
            self._draw_grid(canvas, width, height)

            render_faces = []

            for obj in self.objects:
                if not self.paused:
                    obj.rx += obj.spin_x
                    obj.ry += obj.spin_y
                    obj.rz += obj.spin_z

                cam_verts = []
                proj_verts = []
                for vx, vy, vz in obj.vertices:
                    # Local rotation
                    y1 = vy * math.cos(obj.rx) - vz * math.sin(obj.rx)
                    z1 = vy * math.sin(obj.rx) + vz * math.cos(obj.rx)
                    x2 = vx * math.cos(obj.ry) + z1 * math.sin(obj.ry)
                    z2 = -vx * math.sin(obj.ry) + z1 * math.cos(obj.ry)
                    x3 = x2 * math.cos(obj.rz) - y1 * math.sin(obj.rz)
                    y3 = x2 * math.sin(obj.rz) + y1 * math.cos(obj.rz)

                    # World + Camera transform
cx, cy, cz = self._transform_point(x3 + obj.x, y3 + obj.y, z2 + obj.z)
cam_verts.append((cx, cy, cz))
proj_verts.append(self._project(cx, cy, cz, width, height))
if self.wireframe:
for a, b in obj.edges:
if cam_verts[a][2] > 0.2 and cam_verts[b][2] > 0.2:
x1, y1 = proj_verts[a]
x2, y2 = proj_verts[b]
canvas.create_line(x1, y1, x2, y2, fill=obj.color, width=2)
else:
for idx, face in enumerate(obj.faces):
if any(cam_verts[i][2] <= 0.2 for i in face):
continue
avg_z = sum(cam_verts[i][2] for i in face) / len(face)
pts = [coord for i in face for coord in proj_verts[i]]
shade = max(0.45, 1.0 - (idx * 0.08))
fill = _shade_hex(obj.color, shade)
render_faces.append((avg_z, pts, fill, obj.color))
# Painter's Algorithm: draw furthest polygons first
if not self.wireframe:
render_faces.sort(key=lambda item: item[0], reverse=True)
for _, pts, fill, outline in render_faces:
canvas.create_polygon(pts, fill=fill, outline="#0f111a", width=1)
# HUD Overlay
mode_color = "#00ffaa" if self.mode == "3D" else "#ffb400"
canvas.create_text(
18, 16, anchor="nw",
text=f"AG3D v{version}  |  Mode: {self.mode}  |  FPS: {self.fps}  |  Objects: {len(self.objects)}",
fill=mode_color, font=("Consolas", 12, "bold")
)
canvas.create_text(
18, 38, anchor="nw",
text=f"Trigger: {self.when_function} -> {self.change_CameraInput}  |  Cam: ({self.camera_x:.1f}, {self.camera_y:.1f}, {self.camera_z:.1f})",
fill="#cbd5e1", font=("Consolas", 10)
)
canvas.create_text(
18, height - 24, anchor="sw",
text="[Right-Click] Shift 3D/2D   [WASD/QE] Move   [Arrows] Look   [V] Wireframe   [G] Grid   [Space] Pause   [R] Reset",
fill="#64748b", font=("Consolas", 10)
)
root.after(16, update)
update()
root.mainloop()

Global singleton & exposed variables

engine = AG3DEngine()
def init(induction_Route="3D", when_function="Use_RightMouseButton", change_CameraInput="2D"):
engine.configure(induction_Route, when_function, change_CameraInput)
def add(obj):
return engine.add(obj)
def clear():
engine.clear()
def run(width=960, height=640, title="AG3D Engine"):
engine.run(width=width, height=height, title=title)