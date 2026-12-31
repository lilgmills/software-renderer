def on_key_press(camera, isPressed):
    def handler(event):
        speed = .2
        rotation = .0225
        if event.key == "w" or isPressed(event.key) == "w":
            camera.moveForward(speed)
            
        elif event.key == "s" or isPressed(event.key) == "s":
            camera.moveForward(-speed)
        
        elif event.key == "d" or isPressed(event.key) == "d":
            camera.rotateRightAboutOrigin(rotation)
            
        elif event.key == "a" or isPressed(event.key) == "a":
            camera.rotateRightAboutOrigin(-rotation)
    return handler