def on_key_press(camera):
    def handler(event):
        speed = .2
        rotation = .0225
        if event.char == "w":
            camera.moveForward(speed)
            
        elif event.char == "s":
            camera.moveForward(-speed)
        
        elif event.char == "d":
            camera.rotateRightAboutOrigin(rotation)
            
        elif event.char == "a":
            camera.rotateRightAboutOrigin(-rotation)
        
        
            
    return handler