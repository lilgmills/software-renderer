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
    
    def renderModelsToScreenCoordinates(self, models):
        for model in models:
            model = model["object"]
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
                                                                    vertices=model.culledModel.vertices,
                                                                    faces=model.culledModel.faces)
            
            
            
            model.ndcModel = self.convertClipModelToNDC(model,
                                                        vertices=model.clipSpaceModel.vertices,
                                                        faces=model.clipSpaceModel.faces,
                                                        
                                                        vertexCache = model.clipSpaceModel.vertexCache)
            model.screenModel = self.convertNDCModelToScreen(model,
                                                             vertices=model.ndcModel.vertices,
                                                             faces=model.culledModel.faces,
                                                             normals=model.culledModel.normals,
                                                             centers=model.culledModel.centers,
                                                             
                                                             vertexCache=model.ndcModel.vertexCache)
          
    def createDepthBufferForAllTris(self, models):
        allPrimitives = []
        for model in models:
            faces = model["object"].screenModel.faces                           
            normals = model["object"].screenModel.normals
            centers = model["object"].screenModel.centers
            for face, normal, center in zip(faces, normals, centers):
                allPrimitives.append(
                    {
                        "vertices" : model["object"].screenModel.vertices,
                        "face" : face,
                        "normal" : normal,
                        "center" : center,
                        "material" : model["material"]
                    }
                )
        return allPrimitives
    
    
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
        model.culledModel.faces = []
        model.culledModel.normals = []
        model.culledModel.centers = []
        
        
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
                model.culledModel.faces.append(face)
                model.culledModel.normals.append(normal)
                model.culledModel.centers.append(center)
            if countOOB == 1:
                model.culledModel = self.replaceTwoTriangles(*outBounds,
                                                             *inBounds,
                                                             nv,
                                                             face,
                                                             normal,
                                                             center,
                                                             model)
            if countOOB == 2:
                model.culledmodel = self.replaceOneTriangle(*outBounds,
                                                            *inBounds,
                                                            nv,
                                                            face,
                                                            normal,
                                                            center,
                                                            model)
            if countOOB == 3:
                pass
         
        return model.culledModel
    
    def interpolation(self, v1, v2, t):
        # when t is 0, we get v1. when t is 1, we get v2
        return tuple((u + (v - u)*t for u, v in zip(v1,v2)))
    
    def createInterpolatedVerticesForTwoInBounds(self, inBounds1, inBounds2, outBounds, zPlane):
        tempVertices = []
        
        for inBoundsVert in [inBounds1, inBounds2]:
            t = (zPlane - inBoundsVert["vertex"][2])/(outBounds["vertex"][2] - inBoundsVert["vertex"][2])
            newVertex = {
                "vertex" : self.interpolation(inBoundsVert["vertex"], outBounds["vertex"], t),
                "index" : inBoundsVert["index"]
            }
            tempVertices.append(newVertex)
        return tempVertices
    
    def rotateFaceToOutBoundsfirst(self, face, outBounds):
        temporaryFace = list(face)
        while outBounds["index"] is not temporaryFace[0] - 1:
            tmp = temporaryFace[0]
            temporaryFace[0] = temporaryFace[1]
            temporaryFace[1] = temporaryFace[2]
            temporaryFace[2] = tmp
        return temporaryFace
    
    def orientTemporaryVerticesWithInBoundsVertices(self, inBounds1, inBounds2, tempVertices, temporaryFace):
        # finding the counter-clockwise order of the vertices
        inBoundsVertices = [inBounds1, inBounds2]
        inBoundsVertex1 = [v for v in inBoundsVertices if v["index"] == temporaryFace[1] - 1][0]
        inBoundsVertex2 = [v for v in inBoundsVertices if v["index"] == temporaryFace[2] - 1][0]
        # face = (outBounds, inBoundsVertex1, inBoundsVertex2)
        
        # this ensures that tempVertex1 is the point interpolated between inBounds1 and the outbounds point
        # etc.
        tempVertex1 = tempVertices[0] if tempVertices[0]["index"] is inBoundsVertex1["index"] else tempVertices[1]
        tempVertex2 = tempVertices[0] if tempVertices[0]["index"] is inBoundsVertex2["index"] else tempVertices[1]
        
        return [inBoundsVertex1, inBoundsVertex2, tempVertex1, tempVertex2]
    
    
    def orientFaces(self, inBoundsVertex1, inBoundsVertex2, tempVertex1, tempVertex2):
        tempFace1 = (inBoundsVertex1, inBoundsVertex2, tempVertex2)
        tempFace2 = (inBoundsVertex1, tempVertex2, tempVertex1)
        
        return [tempFace1, tempFace2]
    
    def replaceTwoTriangles(self, outBounds, inBounds1, inBounds2, zPlane, face, normal, center, model):
        tempVertices = self.createInterpolatedVerticesForTwoInBounds(inBounds1, inBounds2, outBounds, zPlane)
        
        # rotating the face so that the out of bounds vertex comes first
        temporaryFace = self.rotateFaceToOutBoundsfirst(face, outBounds)
            
        inBoundsVertex1, inBoundsVertex2, tempVertex1, tempVertex2 = self.orientTemporaryVerticesWithInBoundsVertices(inBounds1, inBounds2, tempVertices, temporaryFace)
        
        model.culledModel.vertices.append(tempVertex1["vertex"])
        vIdx1 = len(model.culledModel.vertices)
        model.culledModel.vertices.append(tempVertex2["vertex"])
        vIdx2 = vIdx1 + 1
        
        tempFace1 = (inBoundsVertex1["index"] + 1, inBoundsVertex2["index"] + 1, vIdx2)
        tempFace2 = (inBoundsVertex1["index"] + 1, vIdx2, vIdx1)
        
        model.culledModel.faces.append(tempFace1)
        model.culledModel.normals.append(normal)
        model.culledModel.centers.append(center)
                
        model.culledModel.faces.append(tempFace2)
        model.culledModel.normals.append(normal)
        model.culledModel.centers.append(center)
                
        return model.culledModel
    
    def createInterpolatedVerticesForOneInBounds(self, inBounds, outBounds1, outBounds2, zPlane):
        tempVertices = []
        for outBoundsVert in [outBounds1, outBounds2]:
            t = (zPlane - inBounds["vertex"][2])/(outBoundsVert["vertex"][2] - inBounds["vertex"][2])
            newVertex = {
                "vertex" : self.interpolation(inBounds["vertex"], outBoundsVert["vertex"], t),
                "index" : outBoundsVert["index"]
            }
            tempVertices.append(newVertex)
        return tempVertices
    
    def rotateFaceToInBoundsfirst(self, face, inBounds):
        temporaryFace = list(face)
        while inBounds["index"] is not temporaryFace[0] - 1:
            tmp = temporaryFace[0]
            temporaryFace[0] = temporaryFace[1]
            temporaryFace[1] = temporaryFace[2]
            temporaryFace[2] = tmp
        return temporaryFace
    
    def orientTemporaryVerticesWithOutBoundsVertices(self, outBounds1, outBounds2, tempVertices, temporaryFace):
        # finding the counter-clockwise order of the vertices
        outBoundsVertices = [outBounds1, outBounds2]
        outBoundsVertex1 = [v for v in outBoundsVertices if v["index"] == temporaryFace[1] - 1][0]
        outBoundsVertex2 = [v for v in outBoundsVertices if v["index"] == temporaryFace[2] - 1][0]
        # face = (outBounds, inBoundsVertex1, inBoundsVertex2)
        
        # this ensures that tempVertex1 is the point interpolated between inBounds1 and the outbounds point
        # etc.
        tempVertex1 = tempVertices[0] if tempVertices[0]["index"] is outBoundsVertex1["index"] else tempVertices[1]
        tempVertex2 = tempVertices[0] if tempVertices[0]["index"] is outBoundsVertex2["index"] else tempVertices[1]
        
        return [outBoundsVertex1, outBoundsVertex2, tempVertex1, tempVertex2]
    
    
    def orientFaces(self, inBoundsVertex1, inBoundsVertex2, tempVertex1, tempVertex2):
        tempFace1 = (inBoundsVertex1, inBoundsVertex2, tempVertex2)
        tempFace2 = (inBoundsVertex1, tempVertex2, tempVertex1)
        
        return [tempFace1, tempFace2]
    
    def replaceOneTriangle(self, outBounds1, outBounds2, inBounds, zPlane, face, normal, center, model):
        tempVertices = self.createInterpolatedVerticesForOneInBounds(inBounds, outBounds1, outBounds2, zPlane)
        
        # rotating the face so that the in bounds vertex comes first
        temporaryFace = self.rotateFaceToInBoundsfirst(face, inBounds)
            
        outBoundsVertex1, outBoundsVertex2, tempVertex1, tempVertex2 = self.orientTemporaryVerticesWithOutBoundsVertices(outBounds1, outBounds2, tempVertices, temporaryFace)
        
        model.culledModel.vertices.append(tempVertex1["vertex"])
        vIdx1 = len(model.culledModel.vertices)
        model.culledModel.vertices.append(tempVertex2["vertex"])
        vIdx2 = vIdx1 + 1
        
        
        tempFace = (inBounds["index"] + 1, vIdx1, vIdx2)
        
        model.culledModel.faces.append(tempFace)
        model.culledModel.normals.append(normal)
        model.culledModel.centers.append(center)
        
        # model.culledModel.tempFaces.append(tempFace)
        # model.tempNormals.append(normal)
        # model.tempCenters.append(center)
        
        return model.culledModel
    
    def convertViewModelToClipSpace(self, model, vertices, faces):
        clipSpaceModel = model.clipSpaceModel       
        # this is where we need to start iterating over faces, because some vertices will not survive clipping
        # we're just going to drop in a placeholder "None" for vertices that need to be clipped

        clipSpaceModel.vertexCache = set()
        for face in faces:
            for idx in face:
                if idx in clipSpaceModel.vertexCache:
                    pass
                else:
                    clipSpaceModel.vertexCache.add(idx)
        
        clipSpaceModel.vertices = []
        for vIdx, coord in enumerate(vertices):
            if vIdx+1 in clipSpaceModel.vertexCache:
                clipSpaceModel.vertices.append(self.convertViewSpaceCoordToClipSpace(coord))
            else:
                clipSpaceModel.vertices.append(None)       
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
    
    
        
    def convertClipModelToNDC(self, model, vertices, faces, vertexCache):
        ndcModel = model.ndcModel       
        ndcModel.vertexCache = vertexCache
        
        ndcModel.vertices = [self.convertClipSpaceCoordToNDC(coord) if coord is not None else None for coord in vertices]
        
        return ndcModel
    
    def convertClipSpaceCoordToNDC(self, coord):
        xc, yc, zc, wc = coord
        xd, yd, zd, wd = xc/wc, yc/wc, zc/wc, 1/wc
        return (xd, yd, zd, wd) 
    
    def convertNDCModelToScreen(self, model, vertices, faces, normals, centers, vertexCache):
        screenModel = model.screenModel
        
        screenModel.faces = faces
        screenModel.normals = normals
        screenModel.centers = centers
        screenModel.vertexCache = vertexCache
        
        # vertexCache = set()
        # for face in faces:
        #     for idx in face:
        #         if idx in vertexCache:
        #             pass
        #         else:
        #             vertexCache.add(idx)
        
        
        screenModel.vertices = []
        for vIdx, coord in enumerate(vertices):
            if vIdx+1 in screenModel.vertexCache:
                screenModel.vertices.append(self.convertNDCCoordToScreen(coord))
            else:
                screenModel.vertices.append(None)
        # screenModel.vertices = []       
        # for vIdx, coord in enumerate(vertices):
        #     if vIdx+1 in vertexCache:
        #         screenModel.vertices.append(self.convertNDCCoordToScreen(coord))
        #     else:
        #         screenModel.vertices.append(None)
        
        # print(screenModel.tempFaces)
        return screenModel
    
    def convertNDCCoordToScreen(self, coord):
        xd, yd = coord[0], coord[1]
        W = self.screen.W
        H = self.screen.H
        xScreen = ((xd + 1)/2) * W
        yScreen = ((yd + 1)/2) * H
        
        return (xScreen, yScreen)
    
    
    
    