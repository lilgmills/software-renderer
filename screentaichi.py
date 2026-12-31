import taichi as ti

@ti.data_oriented
class Viewport:
    def __init__(self, W=1280, H=720):
        self.W = W
        self.H = H
        ti.init(arch=ti.gpu)
        self.window = ti.ui.Window("Taichi 2D Geometry", res=(W, H))
        self.canvas = self.window.get_canvas()
        
        # Store coordinates in Taichi fields (2D vectors)
        self.circle_center = ti.Vector.field(2, dtype=ti.f32, shape=1)
        self.triangle_verts = ti.Vector.field(2, dtype=ti.f32, shape=3)
    @ti.kernel
    def init_geometry(self):
        self.circle_center[0] = [0.3, 0.5]
            
        self.triangle_verts[0] = [0.6, 0.3]
        self.triangle_verts[1] = [0.8, 0.3]
        self.triangle_verts[2] = [0.7, 0.7]

        
        
        # Draw 2D primitives
    def draw2DPrimitives(self):
        

        self.init_geometry()
        self.canvas.circles(self.circle_center, radius=0.08, color=(0.2, 0.7, 1.0))
        self.canvas.triangles(self.triangle_verts, color=(1.0, 0.4, 0.3))
        
        
    def pressKeyEvent(self):
        return self.window.get_event(ti.ui.PRESS)