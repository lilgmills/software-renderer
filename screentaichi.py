import taichi as ti
import numpy as np

@ti.data_oriented
class Viewport:
    def __init__(self, W=1280, H=720):
        self.W = W
        self.H = H
        ti.init(arch=ti.gpu)
        self.window = ti.ui.Window("Taichi 2D Geometry", res=(W, H))
        self.canvas = self.window.get_canvas()
        
        imageFilename = "images\\1280.png"
        
        bg_np = ti.tools.imread(imageFilename).astype(np.float32) / 255.0
        bg_np = ti.tools.imresize(bg_np, W, H)
        
        bg_img = np.ascontiguousarray(bg_np[:, :, :3])
        self.bg_field = ti.Vector.field(3, dtype=ti.f32, shape=(W, H))
        
        
        self.bg_field.from_numpy(bg_img)
        
        self.num_triangles = None
        
        self.max_triangles = 1000

        self.triangles = ti.Vector.field(
            2, dtype=ti.f32, shape=self.max_triangles * 3
        )

        self.colors = ti.Vector.field(
            3, dtype=ti.f32, shape=self.max_triangles * 3
        )
        
    # @ti.kernel
    def initTriangles(self, triangles):
        arr = np.asarray(triangles, dtype=np.float32)
        self.triangles.from_numpy(
            np.pad(
                arr,
                ((0, self.max_triangles * 3 - len(arr)), (0, 0))
        )
    )
        
    def initColors(self, colors):
        arr = np.asarray(colors, dtype=np.float32)
        self.colors.from_numpy(
            np.pad(
                arr,
                ((0, self.max_triangles * 3 - len(arr)), (0, 0))
        )
    )
          
    def pressKeyEvent(self):
        # pressedWASD = self.isPressed("w") or self.isPressed("a") or self.isPressed("s") or self.isPressed("d")
        return self.window.get_event(ti.ui.PRESS)
    
    def isPressed(self, keys):
        return self.window.is_pressed(*keys)
    
    def createBgImage(self):
        self.canvas.set_image(self.bg_field)
        pass