from math import pi as PI, cos, sin, sqrt
from quaternion import Quaternion, qMult, invConjugation, conjugation
from screen import Viewport
from lighting import Lighting
from normals import normal

class Renderer:
    def __init__(self, camera, *models):
        self.camera = camera
        self.models = models
        self.screen = Viewport()
        
        self.lighting = Lighting()
        
        self.framerate = 30
        self.tick = 1000 // self.framerate
        
        self.viewModels = None
        self.clipModels = None
        self.ndcModels = None
        self.screenModels = None
        
        self.modelNormals = None
        self.modelCulledNormals = []
        
        self.modelCenters = None
        self.modelCulledCenters = []
        
        self.screen.canvas.bind("<KeyPress>", self.on_key_press)
        self.render()
        self.screen.window.mainloop()
            
    def render(self):
        self.screen.canvas.delete("all")
        self.screen.canvas.create_image(0, 0, anchor="nw", image=self.screen.tk_image)
        
        self.viewModels = self.convertToViewSpace(self.models, saveNormals=True, saveCenters=True)
        
        self.culledModels = self.cullBackFaces(self.viewModels, self.modelNormals, self.modelCenters)
        
        self.clipModels = self.convertToClipSpace(self.culledModels)
        self.ndcModels = self.convertToNDC(self.clipModels)
        self.screenModels = self.convertToScreen(self.ndcModels)
        
        # put this in a function
        modelIdxs = range(len(self.screenModels))
        self.drawToScreen(modelIdxs, self.screenModels)
            
    
        self.screen.canvas.after(self.tick, self.render)
    
    def drawToScreen(self, modelIdxs, models):
        [self.drawModelToScreen(modelIdx, model) for modelIdx, model in zip(modelIdxs, models)]
        
    def drawModelToScreen(self, modelIdx, model):
        for faceIdx, face in enumerate(model["faces"]):
            idx1 = face[0] - 1
            idx2 = face[1] - 1
            idx3 = face[2] - 1
            
            vertex1 = model["vertices"][idx1]
            vertex2 = model["vertices"][idx2]
            vertex3 = model["vertices"][idx3]
            
            normals = self.modelCulledNormals[modelIdx]
            t = self.lighting.diffuseLightIntensity(normals[faceIdx], self.lighting.diffuseLightDirection)
            
            if(t < 0): surfaceColor = self.lighting.baseColor
            else: surfaceColor = self.lighting.interpolateColors(self.lighting.baseColor, self.lighting.diffuseLightColor, t)

            self.screen.tri(vertex1, vertex2, vertex3, faceColor=surfaceColor.x)
        
    def on_key_press(self, event):
        speed = .5
        rotation = .025
        if event.char == "w":
            baseForward = self.camera.baseForward
            cameraOrientationQuaternion = self.camera.orientationQuaternion()
            direction = conjugation(baseForward, cameraOrientationQuaternion).asList()
            self.camera.position["x"] += speed*direction[1]
            self.camera.position["y"] += speed*direction[2]
            self.camera.position["z"] += speed*direction[3]
        elif event.char == "s":
            baseForward = self.camera.baseForward
            cameraOrientationQuaternion = self.camera.orientationQuaternion()
            direction = conjugation(baseForward, cameraOrientationQuaternion).asList()
            self.camera.position["x"] -= speed*direction[1]
            self.camera.position["y"] -= speed*direction[2]
            self.camera.position["z"] -= speed*direction[3]
        elif event.char == "d":
            x = self.camera.position["x"]
            y = self.camera.position["y"]
            z = self.camera.position["z"]
            w = self.camera.orientation["w"]
            ux = self.camera.orientation["ux"]
            uy = self.camera.orientation["uy"]
            uz = self.camera.orientation["uz"]
            newPosition = conjugation(Quaternion(0, x, y, z), Quaternion(cos(rotation/2), 0, sin(rotation/2), 0)).asList()
            
            self.camera.position["x"] = newPosition[1]
            self.camera.position["y"] = newPosition[2]
            self.camera.position["z"] = newPosition[3]
            
            newOrientation = qMult(Quaternion(w, ux, uy, uz), Quaternion(cos(rotation/2), 0, sin(rotation/2), 0)).asList()
            
            self.camera.orientation["w"] = newOrientation[0]
            self.camera.orientation["ux"] = newOrientation[1]
            self.camera.orientation["uy"] = newOrientation[2]
            self.camera.orientation["uz"] = newOrientation[3]
        elif event.char == "a":
            x = self.camera.position["x"]
            y = self.camera.position["y"]
            z = self.camera.position["z"]
            w = self.camera.orientation["w"]
            ux = self.camera.orientation["ux"]
            uy = self.camera.orientation["uy"]
            uz = self.camera.orientation["uz"]
            newPosition = conjugation(Quaternion(0, x, y, z), Quaternion(cos(-rotation/2), 0, sin(-rotation/2), 0)).asList()
            
            self.camera.position["x"] = newPosition[1]
            self.camera.position["y"] = newPosition[2]
            self.camera.position["z"] = newPosition[3]
            
            newOrientation = qMult(Quaternion(w, ux, uy, uz), Quaternion(cos(-rotation/2), 0, sin(-rotation/2), 0)).asList()
            
            self.camera.orientation["w"] = newOrientation[0]
            self.camera.orientation["ux"] = newOrientation[1]
            self.camera.orientation["uy"] = newOrientation[2]
            self.camera.orientation["uz"] = newOrientation[3]
            
    def convertToViewSpace(self, models, saveNormals=False, saveCenters = False):
        viewModels = [self.convertWorldModelToViewSpace(m) for m in models]
        if(saveNormals):
            self.modelNormals = self.saveNormals(viewModels)
        if(saveCenters):
            self.modelCenters = self.saveCenters(viewModels)
        return viewModels
        
    def convertWorldModelToViewSpace(self, model):
        viewModel = {key:value for key, value in model.items()}
        viewModel["vertices"] = [self.convertWorldCoordToViewSpace(coord) for coord in model["vertices"]]
        return viewModel
        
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
    
    def convertToClipSpace(self, viewModels):
        clipModels = [self.convertViewModelToClipSpace(m) for m in viewModels]
        return clipModels
    
    def convertViewModelToClipSpace(self, viewModel):
        clipModel = {key:value for key, value in viewModel.items()}
        clipModel["vertices"] = [self.convertViewSpaceCoordToClipSpace(coord) for coord in viewModel["vertices"]]
        return clipModel
    
    def convertViewSpaceCoordToClipSpace(self, coord):
        xv, yv, zv, wv = coord[0], coord[1], coord[2], 1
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
    
    def convertToNDC(self, clipModels):
        ndcModels = [self.convertClipModelToNDC(m) for m in clipModels]
        return ndcModels
    
    def convertClipModelToNDC(self, clipModel):
        ndcModel = {key:value for key, value in clipModel.items()}
        ndcModel["vertices"] = [self.convertClipSpaceCoordToNDC(coord) for coord in clipModel["vertices"]]
        return ndcModel
    
    def convertClipSpaceCoordToNDC(self, coord):
        xc, yc, zc, wc = coord
        xd, yd, zd, wd = xc/wc, yc/wc, zc/wc, 1/wc
        return (xd, yd, zd, wd)
    
    def convertToScreen(self, ndcModels):
        screenModels = [self.convertNDCModelToScreen(m) for m in ndcModels]
        return screenModels
    
    def convertNDCModelToScreen(self, ndcModel):
        screenModel = {key:value for key, value in ndcModel.items()}
        screenModel["vertices"] = [self.convertNDCCoordToScreen(coord) for coord in ndcModel["vertices"]]
        return screenModel
    
    def convertNDCCoordToScreen(self, coord):
        xd, yd = coord[0], coord[1]
        W = self.screen.W
        H = self.screen.H
        xScreen = ((xd + 1)/2) * W
        yScreen = ((yd + 1)/2) * H
        
        return (xScreen, yScreen)
    
    def saveNormals(self, viewModels):
        modelNormals = []
        for m in viewModels:
            normals = []
            for face in m["faces"]:
                i1 = face[0] - 1
                i2 = face[1] - 1
                i3 = face[2] - 1
                
                v1 = m["vertices"][i1]
                v2 = m["vertices"][i2]
                v3 = m["vertices"][i3]
                
                normals.append(normal(v1, v2, v3))
            modelNormals.append(normals)
        return modelNormals
    
    def saveCenters(self, viewModels):
        return [self.saveModelCenters(m) for m in viewModels]
    
    def saveModelCenters(self, viewModel):
        modelCenters = []
        for face in viewModel["faces"]:
            i1 = face[0] - 1
            i2 = face[1] - 1
            i3 = face[2] - 1
        
            v1 = viewModel["vertices"][i1]
            v2 = viewModel["vertices"][i2]
            v3 = viewModel["vertices"][i3]
            faceCenter = tuple((v1[i] + v2[i] + v3[i])/3 for i in range(3))
            modelCenters.append(faceCenter)
        return modelCenters
        
    def cullBackFaces(self, viewModels, modelNormals, modelCenters):
        self.modelCulledNormals = []
        culledModels = [self.cullBackFacesForModel(m, modelNormals[modelIdx], modelCenters[modelIdx])
                        for modelIdx, m in enumerate(viewModels)]
        return culledModels
        
        
    def cullBackFacesForModel(self, model, normals, centers):
        culledViewModel = {key:value for key, value in model.items()}
        
        survivingNormals = []
        survivingFaces = []
        
        for faceIdx, (normal, center) in enumerate(zip(normals, centers)):
            if self.isBackFace(normal, center):
                pass
            else:
                face = model["faces"][faceIdx]
                survivingFaces.append(face)
                survivingNormals.append(normals[faceIdx])
        culledViewModel["faces"] = survivingFaces
        
        self.modelCulledNormals.append(survivingNormals)
        return culledViewModel
        
    
    def isBackFace(self, normal, center):
        # normalize the center's coordinate in view space
        # get the direction from the camera to the face center
        
        distCenter = sqrt(sum(el**2 for el in center))
        centerNormed = [el/distCenter for el in center]
        
        dotProduct = sum(u*-v for u, v in zip(normal, centerNormed))
        return dotProduct <= 0