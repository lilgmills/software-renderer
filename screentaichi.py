import taichi as ti
import numpy as np

@ti.data_oriented
class Viewport:
    def __init__(self, W=1280, H=720):
        self.W = W
        self.H = H
        ti.init(arch=ti.gpu)
        self.gui = ti.GUI("Taichi 2D Geometry", res=(W, H), fast_gui=True)
        # self.canvas = self.window.get_canvas()
        
        # Store coordinates in Taichi fields (2D vectors)
        # self.circle_center = ti.Vector.field(2, dtype=ti.f32, shape=1)
        # self.triangle_verts = ti.Vector.field(2, dtype=ti.f32, shape=3)
        
        imageFilename = "images\\1280.png"
        
        
        bg_np = ti.tools.imread(imageFilename).astype(np.float32) / 255.0
        bg_np = ti.tools.imresize(bg_np, W, H)
        
        bg_img = np.ascontiguousarray(bg_np[:, :, :3])
        self.bg_field = ti.Vector.field(3, dtype=ti.f32, shape=(W, H))
        
        
        self.bg_field.from_numpy(bg_img)  
        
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
        return self.gui.get_event(ti.GUI.PRESS)
    
    def isPressed(self, key):
        return self.gui.is_pressed(key, ti.GUI.UP)
    
    def create_image(self):
        self.gui.set_image(self.bg_field)
        pass