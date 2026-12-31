def on_key_press(camera):
    def handler(event):
        speed = .2
        rotation = .0225
        if event.key == "w":
            camera.moveForward(speed)
            
        elif event.key == "s":
            camera.moveForward(-speed)
        
        elif event.key == "d":
            camera.rotateRightAboutOrigin(rotation)
            
        elif event.key == "a":
            camera.rotateRightAboutOrigin(-rotation)
    return handler