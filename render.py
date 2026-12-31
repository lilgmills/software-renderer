
from screen import Viewport
from lighting import *

from controller import on_key_press
from adaptrender import AdaptRenderer

class Renderer(AdaptRenderer):
    def __init__(self, camera, *models):
        super().__init__(camera, *models)
        
        self.screen = Viewport()
        
        # on_key_press(self.camera) returns an event handler which
        # by default takes "event" as an argument
        self.screen.canvas.bind("<KeyPress>", on_key_press(self.camera))
        self.render()
        self.screen.window.mainloop()
    
    def screenRenderPrimitive(self, primitive):
        idx1 = primitive["face"][0] - 1
        idx2 = primitive["face"][1] - 1
        idx3 = primitive["face"][2] - 1
        
        vertex1 = primitive["vertices"][idx1]
        vertex2 = primitive["vertices"][idx2]
        vertex3 = primitive["vertices"][idx3]
        
        diffuseT = diffuseLightIntensity(primitive["normal"], self.lighting.lightDirection)
        
        def allowWideInterp(T):
            return .8*(T + .25)
        
        wideT = allowWideInterp(diffuseT)
        if(wideT < 0): surfaceColor = primitive["material"].ambient
        else: surfaceColor = interpolateColors(primitive["material"].ambient, primitive["material"].diffuse, wideT)

        
        # Specular highlight
        centerPos = primitive["center"]
        normalCenter = normalize([-x for x in centerPos])
                    
        specularT = specularLightIntensity(normalCenter, self.lighting.lightDirection, primitive["normal"])
        if(specularT > 0): surfaceColor = interpolateColors(surfaceColor, primitive["material"].specular, specularT**primitive["material"].exponent)
        
        self.screen.tri(vertex1, vertex2, vertex3, faceColor=surfaceColor.x)
    
    def render(self):
        self.screen.canvas.delete("all")
        self.screen.canvas.create_image(0, 0, anchor="nw", image=self.screen.tk_image)
        
        self.renderModelsToScreenCoordinates(self.models)

        depthBuffer = self.createDepthBufferForAllTris(self.models)
        
        def sortByZ(primitive):
            return primitive["center"][2]
        
        depthBuffer.sort(key=sortByZ)
        
        for primitive in depthBuffer:
            self.screenRenderPrimitive(primitive)
            
        self.screen.canvas.after(self.tick, self.render)