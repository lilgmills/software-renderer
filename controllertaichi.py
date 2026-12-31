def on_key_press(camera, isPressed):
    def handler(key):
        speed = .2
        rotation = .0225
        if key == "w" or isPressed(key) == "w":
            camera.moveForward(speed)
            
        elif key == "s" or isPressed(key) == "s":
            camera.moveForward(-speed)
        
        elif key == "d" or isPressed(key) == "d":
            camera.rotateRightAboutOrigin(rotation)
            
        elif key == "a" or isPressed(key) == "a":
            camera.rotateRightAboutOrigin(-rotation)
    return handler