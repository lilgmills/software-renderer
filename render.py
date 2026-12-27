from math import pi as PI, cos, sin, sqrt
from quaternion import Quaternion, qMult, invConjugation, conjugation
from screen import Viewport
from lighting import Lighting
from normals import normal
from controller import on_key_press

class Renderer:
    def __init__(self, camera, *models):
        self.camera = camera
        self.models = models
        self.screen = Viewport()
        
        self.lighting = Lighting()
        
        self.framerate = 30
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
            model.viewModel = self.convertWorldModelToViewSpace(model)
            
            model.viewModel.normals = self.saveNormals(model.viewModel)
            model.viewModel.centers = self.saveCenters(model.viewModel)
            
            model.culledModel = self.cullBackFacesForModel(model)
          
            model.clipSpaceModel = self.convertViewModelToClipSpace(model)
            # model.clippedModel = self.convertClipModelToNDC(model)
            model.ndcModel = self.convertClipModelToNDC(model)
            model.screenModel = self.convertNDCModelToScreen(model)
            
        for model in self.models:
            self.drawModelToScreen(model)
            
        self.screen.canvas.after(self.tick, self.render)
          
    def drawModelToScreen(self, model):
        normals = model.screenModel.normals
        for faceIdx, face in enumerate(model.screenModel.faces):
            idx1 = face[0] - 1
            idx2 = face[1] - 1
            idx3 = face[2] - 1
            
            vertex1 = model.screenModel.vertices[idx1]
            vertex2 = model.screenModel.vertices[idx2]
            vertex3 = model.screenModel.vertices[idx3]
            t = self.lighting.diffuseLightIntensity(normals[faceIdx], self.lighting.diffuseLightDirection)
            
            if(t < 0): surfaceColor = self.lighting.baseColor
            else: surfaceColor = self.lighting.interpolateColors(self.lighting.baseColor, self.lighting.diffuseLightColor, t)

            self.screen.tri(vertex1, vertex2, vertex3, faceColor=surfaceColor.x)
        
    def convertWorldModelToViewSpace(self, model):
        model.viewModel.vertices = [self.convertWorldCoordToViewSpace(coord)
                              for coord in model.worldModel.vertices]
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
    
    def convertViewModelToClipSpace(self, model):
        clipSpaceModel = model.clipSpaceModel
        clipSpaceModel.faces = model.culledModel.faces[::]
        clipSpaceModel.normals = model.culledModel.normals[::]
        clipSpaceModel.centers = model.culledModel.centers[::]
        
        
        clipSpaceModel.vertices = [self.convertViewSpaceCoordToClipSpace(coord)
                              for coord in model.culledModel.vertices]
        
        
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
        zc = -((fv + nv) / (fv - nv)) * zv - (2 * fv * nv) / (fv - nv)
        wc = -zv
        
        return (xc, yc, zc, wc)
    
    def convertClipModelToNDC(self, model):
        ndcModel = model.ndcModel
        ndcModel.faces = model.clipSpaceModel.faces[::]
        ndcModel.normals = model.clipSpaceModel.normals[::]
        ndcModel.centers = model.clipSpaceModel.centers[::]
        
        ndcModel.vertices = [self.convertClipSpaceCoordToNDC(coord)
                                for coord in model.clipSpaceModel.vertices]
        return ndcModel
    
    def convertClipSpaceCoordToNDC(self, coord):
        xc, yc, zc, wc = coord
        xd, yd, zd, wd = xc/wc, yc/wc, zc/wc, 1/wc
        return (xd, yd, zd, wd) 
    
    def convertNDCModelToScreen(self, model):
        screenModel = model.screenModel
        
        screenModel.faces = model.ndcModel.faces[::]
        screenModel.normals = model.ndcModel.normals[::]
        screenModel.centers = model.ndcModel.centers[::]
        
        screenModel.vertices = [self.convertNDCCoordToScreen(coord)
                                   for coord in model.ndcModel.vertices]
        return screenModel
    
    def convertNDCCoordToScreen(self, coord):
        xd, yd = coord[0], coord[1]
        W = self.screen.W
        H = self.screen.H
        xScreen = ((xd + 1)/2) * W
        yScreen = ((yd + 1)/2) * H
        
        return (xScreen, yScreen)
    
    def saveNormals(self, viewModel):
        normals = []
        for face in viewModel.faces:
            i1 = face[0] - 1
            i2 = face[1] - 1
            i3 = face[2] - 1
            
            v1 = viewModel.vertices[i1]
            v2 = viewModel.vertices[i2]
            v3 = viewModel.vertices[i3]
            
            normals.append(normal(v1, v2, v3))
        return normals
    
    def saveCenters(self, viewModel):
        centers = []
        for face in viewModel.faces:
            i1 = face[0] - 1
            i2 = face[1] - 1
            i3 = face[2] - 1
        
            v1 = viewModel.vertices[i1]
            v2 = viewModel.vertices[i2]
            v3 = viewModel.vertices[i3]
            faceCenter = tuple((v1[i] + v2[i] + v3[i])/3 for i in range(3))
            centers.append(faceCenter)
        return centers
    
    def cullBackFacesForModel(self, model):
        culledViewModel = model.culledModel
        culledViewModel.vertices = model.viewModel.vertices[::]
        culledViewModel.faces = model.viewModel.faces[::]
        
        faces = model.viewModel.faces
        normals = model.viewModel.normals
        centers = model.viewModel.centers
        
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