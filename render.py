from math import pi as PI, cos, sin, sqrt
from quaternion import Quaternion, qMult, invConjugation, conjugation
from screen import Viewport
from lighting import *
from normals import normal
from controller import on_key_press

class Renderer:
    def __init__(self, camera, *models):
        self.camera = camera
        self.models = list(models)
        self.screen = Viewport()
        
        self.lighting = Lighting(baseColor=(148, 15, 129))
        
        self.framerate = 100
        self.tick = 1000 // self.framerate
        
        # on_key_press(self.camera) returns an event handler which
        # by default takes "event" as an argument
        self.screen.canvas.bind("<KeyPress>", on_key_press(self.camera))
        self.render()
        self.screen.window.mainloop()
            
    def render(self):
        self.screen.canvas.delete("all")
        self.screen.canvas.create_image(0, 0, anchor="nw", image=self.screen.tk_image)
        
        for model in self.models:
            model.viewModel = self.convertWorldModelToViewSpace(model,
                                                                vertices=model.worldModel.vertices)
            
            model.viewModel.normals = self.saveNormals(vertices=model.viewModel.vertices,
                                                       faces=model.viewModel.faces)
            model.viewModel.centers = self.saveCenters(vertices=model.viewModel.vertices,
                                                       faces=model.viewModel.faces)
            
            model.culledModel = self.cullBackFacesForModel(model,
                                                           faces=model.viewModel.faces,
                                                           normals=model.viewModel.normals,
                                                           centers=model.viewModel.centers)
            
            # clip near faces, then transform to clip space and do the other planes
            model.culledModel = self.generateTemporaryGeometry(model,
                                                                vertices=model.viewModel.vertices,
                                                                faces=model.culledModel.faces,
                                                                normals=model.culledModel.normals,
                                                                centers=model.culledModel.centers)
            
            model.clipSpaceModel = self.convertViewModelToClipSpace(model,
                                                                    vertices=model.culledModel.vertices)
            
            
            
            model.ndcModel = self.convertClipModelToNDC(model,
                                                        vertices=model.clipSpaceModel.vertices)
            model.screenModel = self.convertNDCModelToScreen(model,
                                                             vertices=model.ndcModel.vertices,
                                                             faces=model.culledModel.faces,
                                                             normals=model.culledModel.normals,
                                                             centers=model.culledModel.centers)
        def createDepthBufferForAllTris(models):
            allPrimitives = []
            for model in models:
                for face, normal, center in zip(model.screenModel.faces,
                                                model.screenModel.normals,
                                                model.screenModel.centers):
                    allPrimitives.append(
                        {
                            "vertices" : model.screenModel.vertices,
                            "face" : face,
                            "normal" : normal,
                            "center" : center,
                        }
                    )
            return allPrimitives
        
        depthBuffer = createDepthBufferForAllTris(self.models)
        
        def sortByZ(primitive):
            return primitive["center"][2]
        
        depthBuffer.sort(key=sortByZ)
        for primitive in depthBuffer:
            
            idx1 = primitive["face"][0] - 1
            idx2 = primitive["face"][1] - 1
            idx3 = primitive["face"][2] - 1
            
            vertex1 = primitive["vertices"][idx1]
            vertex2 = primitive["vertices"][idx2]
            vertex3 = primitive["vertices"][idx3]
            
            diffuseT = diffuseLightIntensity(primitive["normal"], self.lighting.lightDirection)
            
            if(.8*(diffuseT + .25) < 0): surfaceColor = self.lighting.baseColor
            else: surfaceColor = interpolateColors(self.lighting.baseColor, self.lighting.diffuseLightColor, .8*(diffuseT + .25))

            
            # Specular highlight
            centerPos = primitive["center"]
            normalCenter = normalize([-x for x in centerPos])
                       
            specularT = specularLightIntensity(normalCenter, self.lighting.lightDirection, primitive["normal"])
            if(specularT > 0): surfaceColor = interpolateColors(surfaceColor, self.lighting.specularHighlightColor, specularT**12)
            
            self.screen.tri(vertex1, vertex2, vertex3, faceColor=surfaceColor.x)
            
        self.screen.canvas.after(self.tick, self.render)
        
    def convertWorldModelToViewSpace(self, model, vertices):
        model.viewModel.vertices = [self.convertWorldCoordToViewSpace(coord)
                              for coord in vertices]
        return model.viewModel
        
    def convertWorldCoordToViewSpace(self, coord):
        
        if len(coord) != 3:
            raise ValueError("coordinate must have 3 entries: {}".format(coord))
        # translate point according to camera coordinates
        # treat as a pure quaternion (no scalar value)
        cx, cy, cz = self.camera.position["x"], self.camera.position["y"], self.camera.position["z"]
        translatedCoord = Quaternion(0, coord[0] - cx, coord[1] - cy, coord[2] - cz)
        
        # conjugate by the camera orietentation
        w = self.camera.orientation["w"]
        ux = self.camera.orientation["ux"]
        uy = self.camera.orientation["uy"]
        uz = self.camera.orientation["uz"]
        rotatedCoord = invConjugation(translatedCoord, Quaternion(w, ux, uy, uz))
        
        quaternionAsTuple = tuple(rotatedCoord.asList()[1:])
        
        return quaternionAsTuple
    
    def saveNormals(self, vertices, faces):
        normals = []
        for face in faces:
            i1 = face[0] - 1
            i2 = face[1] - 1
            i3 = face[2] - 1
            
            v1 = vertices[i1]
            v2 = vertices[i2]
            v3 = vertices[i3]
            
            normals.append(normal(v1, v2, v3))
        return normals
    
    def saveCenters(self, vertices, faces):
        centers = []
        for face in faces:
            i1 = face[0] - 1
            i2 = face[1] - 1
            i3 = face[2] - 1
        
            v1 = vertices[i1]
            v2 = vertices[i2]
            v3 = vertices[i3]
            faceCenter = tuple((v1[i] + v2[i] + v3[i])/3 for i in range(3))
            centers.append(faceCenter)
        return centers
    
    def cullBackFacesForModel(self, model, faces, centers, normals):
        culledViewModel = model.culledModel
        
        culledViewModel.faces = []
        culledViewModel.normals = []
        culledViewModel.centers = []
        
        for face, normal, center in zip(faces, normals, centers):
            
            if self.isBackFace(normal, center):
                pass
            else:
                culledViewModel.faces.append(face)
                culledViewModel.normals.append(normal)
                culledViewModel.centers.append(center)
        
        return culledViewModel
          
    def isBackFace(self, normal, center):
        # normalize the center's coordinate in view space
        # get the direction from the camera to the face center
        
        distCenter = sqrt(sum(el**2 for el in center))
        centerNormed = [el/distCenter for el in center]
        
        dotProduct = sum(u*-v for u, v in zip(normal, centerNormed))
        return dotProduct <= 0
    
    def generateTemporaryGeometry(self, model, vertices, faces, normals, centers):
        nv = -self.camera.nearClip
        
        model.culledModel.vertices = vertices
        for face, normal, center in zip(faces, normals, centers):
            idx1, idx2, idx3 = [i - 1 for i in face]
            vertex1 = {
                "vertex": vertices[idx1],
                "index" : idx1,
                "OOB": False,
                } 
            vertex2 = {
                "vertex" : vertices[idx2],
                "index" : idx2,
                "OOB" : False
                }
            vertex3 = {
                "vertex" : vertices[idx3],
                "index" : idx3,
                "OOB" : False
                }
            
            for vertex in [vertex1, vertex2, vertex3]:
                if vertex["vertex"][2] > nv:
                    vertex["OOB"] = True
            
            outBounds = [vertex for vertex in [vertex1, vertex2, vertex3] if vertex["OOB"]]
            inBounds = [vertex for vertex in [vertex1, vertex2, vertex3] if not vertex["OOB"]]
            countOOB = len(outBounds)
            
            if countOOB == 0:
                pass
            if countOOB == 1:
                model.culledModel = self.replaceOneTriangle(*outBounds, *inBounds, face, model)
            if countOOB == 2:
                model.culledmodel = self.replaceTwoTriangles(*outBounds, *inBounds, face, model)
            if countOOB == 3:
                # If we don't do all of this, the indices will be messed up later
                model.culledModel.faces.remove(face)
                model.culledModel.normals.remove(normal)
                model.culledModel.centers.remove(center)
         
        return model.culledModel
    
    def replaceOneTriangle(self, outBounds, inBounds1, inBounds2, face, model):

        return model.culledModel
    
    def replaceTwoTriangles(self, outBounds1, outBounds2, inBounds, face, model):
        return model.culledModel
    
    def convertViewModelToClipSpace(self, model, vertices):
        clipSpaceModel = model.clipSpaceModel       
        
        clipSpaceModel.vertices = [self.convertViewSpaceCoordToClipSpace(coord)
                              for coord in vertices]
        
        
        return clipSpaceModel
    
    def convertViewSpaceCoordToClipSpace(self, coord):
        xv, yv, zv = coord
        
        wvp = self.camera.widthViewPlane
        hvp = self.camera.heightViewPlane
        nv = self.camera.nearClip
        fv = self.camera.farClip
        
        zFocal = self.camera.zFocal
        xc = zFocal * xv / (wvp / 2)
        yc = zFocal * yv / (hvp / 2)
        # zc = ((fv + nv) / (fv - nv)) * (zv - nv) - nv
        zc = -((fv + nv) / (fv - nv)) * zv - (2 * fv * nv) / (fv - nv)
        wc = -zv
        
        return (xc, yc, zc, wc)
    
    
        
    def convertClipModelToNDC(self, model, vertices):
        ndcModel = model.ndcModel
        
        ndcModel.vertices = [self.convertClipSpaceCoordToNDC(coord)
                                for coord in vertices]
        return ndcModel
    
    def convertClipSpaceCoordToNDC(self, coord):
        xc, yc, zc, wc = coord
        xd, yd, zd, wd = xc/wc, yc/wc, zc/wc, 1/wc
        return (xd, yd, zd, wd) 
    
    def convertNDCModelToScreen(self, model, vertices, faces, normals, centers):
        screenModel = model.screenModel
        
        screenModel.faces = faces
        screenModel.normals = normals
        screenModel.centers = centers
        
        screenModel.vertices = [self.convertNDCCoordToScreen(coord)
                                   for coord in vertices]
        return screenModel
    
    def convertNDCCoordToScreen(self, coord):
        xd, yd = coord[0], coord[1]
        W = self.screen.W
        H = self.screen.H
        xScreen = ((xd + 1)/2) * W
        yScreen = ((yd + 1)/2) * H
        
        return (xScreen, yScreen)
    
    
    
    