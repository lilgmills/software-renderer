from math import sin, cos
from quaternion import Quaternion, conjugation, qMult

def on_key_press(camera):
    def handler(event):
        speed = .2
        rotation = .0225
        if event.char == "w":
            baseForward = camera.baseForward
            cameraOrientationQuaternion = camera.orientationQuaternion()
            direction = conjugation(baseForward, cameraOrientationQuaternion).asList()
            dx, dy, dz = speed*direction[1], speed*direction[2], speed*direction[3]
            camera.changePosition(dx, dy, dz)
            
        elif event.char == "s":
            baseForward = camera.baseForward
            cameraOrientationQuaternion = camera.orientationQuaternion()
            direction = conjugation(baseForward, cameraOrientationQuaternion).asList()
            dx, dy, dz = -speed*direction[1], -speed*direction[2], -speed*direction[3]
            camera.changePosition(dx, dy, dz)
        
        elif event.char == "d":
            x, y, z, = camera.getPosition()
            w, ux, uy, uz = camera.getOrientation()
            newPosition = conjugation(Quaternion(0, x, y, z), Quaternion(cos(rotation/2), 0, sin(rotation/2), 0)).asList()
            
            newX, newY, newZ = newPosition[1:]
            camera.setPosition(newX, newY, newZ)
            
            newOrientation = qMult(Quaternion(w, ux, uy, uz), Quaternion(cos(rotation/2), 0, sin(rotation/2), 0)).asList()
            newW, newUx, newUy, newUz = newOrientation
            camera.setOrientation(newW, newUx, newUy, newUz)
            
        elif event.char == "a":
            x, y, z =camera.getPosition()
            w, ux, uy, uz = camera.getOrientation()
            newPosition = conjugation(Quaternion(0, x, y, z), Quaternion(cos(-rotation/2), 0, sin(-rotation/2), 0)).asList()
            
            newX, newY, newZ = newPosition[1:]
            camera.setPosition(newX, newY, newZ)
            
            newOrientation = qMult(Quaternion(w, ux, uy, uz), Quaternion(cos(-rotation/2), 0, sin(-rotation/2), 0)).asList()
            newW, newUx, newUy, newUz = newOrientation
            
            camera.setOrientation(newW, newUx, newUy, newUz)
    return handler