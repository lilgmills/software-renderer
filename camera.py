from math import pi as PI
from math import sin, tan
from quaternion import Quaternion, qMult, conjugation, invConjugation

class Camera:
    def __init__(self, position=(0, 5, 25), orientation=(0, 0, 0, -1)):
        self.position = {
                "x":position[0],
                "y":position[1],
                "z":position[2]
            }
        
        self.orientation = {
                "w":orientation[0],
                "ux":orientation[1],
                "uy":orientation[2],
                "uz":orientation[3],
            }
        
        self.halfFOV = 2*PI/9
        self.aspectRatio = 16/9
        self.zFocal = .1
        self.widthViewPlane = 2*tan(self.halfFOV)*self.zFocal
        self.heightViewPlane = self.widthViewPlane / self.aspectRatio
        
        self.nearClip = .3
        self.farClip = 100
        
        self.baseForward = Quaternion(0, 0, 0, -1)
        
    def orientationQuaternion(self):
        w = self.orientation["w"]
        ux = self.orientation["ux"]
        uy = self.orientation["uy"]
        uz = self.orientation["uz"]
        return Quaternion(w, ux, uy, uz)
    
    def direction(self):
        orientationQuaternion = self.orientationQuaternion()
        cameraDirection = conjugation(self.baseForward, orientationQuaternion)
        return cameraDirection.asList()[1:]
    
    def changePosition(self, delta_x, delta_y, delta_z):
        self.position["x"] += delta_x
        self.position["y"] += delta_y
        self.position["z"] += delta_z
        
    def setPosition(self, x, y, z):
        self.position["x"] = x
        self.position["y"] = y
        self.position["z"] = z
        
    def getPosition(self):
        x, y, z = self.position["x"], self.position["y"], self.position["z"]
        return (x, y, z)
    
    
    def setOrientation(self, w, ux, uy, uz):
        self.orientation["w"] = w
        self.orientation["ux"] = ux
        self.orientation["uy"] = uy
        self.orientation["uz"] = uz
    
    def getOrientation(self):
        w = self.orientation["w"]
        ux = self.orientation["ux"]
        uy = self.orientation["uy"]
        uz = self.orientation["uz"]
        return (w, ux, uy, uz)
    
    
        
    