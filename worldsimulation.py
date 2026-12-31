from camera import Camera
from render import Renderer
from rendertaichi import RendererTaichi

class WorldLocation:
    def __init__(self, model, origin=(0,0,0)):
        self.model = model
        self.origin = origin
        
    def intoWorldSpace(self):
        N = len(self.model.vertices)
        for i in range(N):
            x, y, z = self.model.vertices[i]
            ox, oy, oz = self.origin
            newX = x - ox
            newY = y - oy
            newZ = z - oz
            
            self.model.worldModel.vertices[i] = (newX, newY, newZ)
        return self.model

class World:
    def __init__(self, *models, renderer=None):
        self.models = [
            {
                "object": WorldLocation(model["object"], model["object"].origin).intoWorldSpace(),
                "material": model["material"]
            }
                for model in models
            ]
        self.camera = Camera(position=(0, 5, 25), orientation=(1, 0, 0, 0))
        if renderer=="taichi":
            self.renderer = RendererTaichi(self.camera, *self.models)
        if renderer is None:    
            self.renderer = Renderer(self.camera, *self.models)
    
    
        
        