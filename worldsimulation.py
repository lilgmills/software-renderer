from camera import Camera
from render import Renderer

class WorldLocation:
    def __init__(self, model, origin=(0,0,0)):
        self.model = model
        self.origin = origin
        
    def intoWorldSpace(self):
        N = len(self.model["vertices"])
        for i in range(N):
            newX = self.model["vertices"][i][0] - self.origin[0]
            newY = self.model["vertices"][i][1] - self.origin[1]
            newZ = self.model["vertices"][i][2] - self.origin[2]
            
            self.model["vertices"][i] = (newX, newY, newZ)
        return self.model

class World:
    def __init__(self, *models):
        self.models = [WorldLocation(model["model"], model["origin"]).intoWorldSpace() for model in models]
        self.camera = Camera(position=(0, 5, 25), orientation=(1, 0, 0, 0))
        self.renderer = Renderer(self.camera, *self.models)
    
    
        
        