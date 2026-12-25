from math import pi as PI
from math import sin
from quaternion import Quaternion, qMult, conjugation, invConjugation

class Camera:
    def __init__(self, position=(0, 5, 25), orientation=(1, 0, 0, 0)):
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
        
        self.halfFOV = PI/4
        self.aspectRatio = 16/9
        self.zFocal = 1
        self.widthViewPlane = 2*sin(self.halfFOV)
        self.heightViewPlane = self.widthViewPlane / self.aspectRatio
        
        self.nearClip = 2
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
                