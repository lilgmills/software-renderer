from adaptrender import AdaptRenderer
from screentaichi import Viewport
from controllertaichi import on_key_press
from lighting import *

class RendererTaichi(AdaptRenderer):
    def __init__(self, camera, *models):
        super().__init__(camera, *models)
        
        self.screen = Viewport()
        self.controller = on_key_press(camera, self.screen.isPressed)

        while self.screen.window.running:
            # while self.screen.pressKeyEvent():
            #     self.controller(self.screen.window.event.key)
            controlKeys = ["w", "a", "s", "d"]
            if self.screen.isPressed(controlKeys):
                self.controller([key for key in controlKeys if self.screen.isPressed(key)][0])
            self.render()
            
            self.screen.window.show()
            
    def createDepthBufferForAllTris(self, models):
        allPrimitives = []
        for model in models:
            faces = model["object"].screenModel.faces                           
            normals = model["object"].screenModel.normals
            centers = model["object"].screenModel.centers
            for faceIdx, (face, normal, center) in enumerate(zip(faces, normals, centers)):
                allPrimitives.append(
                    {
                        "vertices" : model["object"].screenModel.vertices,
                        "face" : face,
                        "normal" : normal,
                        "center" : center,
                        "material" : model["material"],
                        "index" : faceIdx
                    }
                )
        return allPrimitives       
               
    def render(self):
        self.screen.createBgImage()
        self.renderModelsToScreenCoordinates(self.models)
        
        depthBuffer = self.createDepthBufferForAllTris(self.models)
        
        def sortByZ(primitive):
            return primitive["center"][2]
        
        sortedDepthBuffer = sorted(depthBuffer, key=sortByZ)
        
        
        if (len(depthBuffer) > 0):
            vertices = depthBuffer[0]["vertices"]
        
        triangles = []
        colors = []
        for primitive in sortedDepthBuffer:
            face = primitive["face"]
            idx1 = face[0] - 1
            idx2 = face[1] - 1
            idx3 = face[2] - 1
            vertex1 = vertices[idx1]
            vertex2 = vertices[idx2]
            vertex3 = vertices[idx3]
            triangles.append([vertex1[0]/self.screen.W, vertex1[1]/self.screen.H])
            triangles.append([vertex2[0]/self.screen.W, vertex2[1]/self.screen.H])
            triangles.append([vertex3[0]/self.screen.W, vertex3[1]/self.screen.H])
            
            diffuseT = diffuseLightIntensity(primitive["normal"], self.lighting.lightDirection)
            def allowWideInterp(T):
                return .8*(T + .25)
            wideT = allowWideInterp(diffuseT)
            if(wideT < 0): surfaceColor = primitive["material"].ambient
            else: surfaceColor = interpolateColors(primitive["material"].ambient, primitive["material"].diffuse, wideT)
            centerPos = primitive["center"]
            normalCenter = normalize([-x for x in centerPos])
            specularT = specularLightIntensity(normalCenter, self.lighting.lightDirection, primitive["normal"])
            if(specularT > 0): surfaceColor = interpolateColors(surfaceColor, primitive["material"].specular, specularT**primitive["material"].exponent)
            
            colors.append([surfaceColor.r/255, surfaceColor.g/255, surfaceColor.b/255])
            colors.append([surfaceColor.r/255, surfaceColor.g/255, surfaceColor.b/255])
            colors.append([surfaceColor.r/255, surfaceColor.g/255, surfaceColor.b/255])
            
            
        if (len(triangles) > 1):
            self.screen.initTriangles(triangles)
            self.screen.initColors(colors)
            self.screen.canvas.triangles(self.screen.triangles, per_vertex_color=self.screen.colors)
        
        
        