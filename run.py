from worldsimulation import *
from gem import gem

if __name__=="__main__":
    models = [
        {
            "model": gem(),
            "origin": (0,0,0)
        }
    ]
    world = World(*models)
    
    print([m for m in world.renderer.convertToViewSpace()])
    print([m for m in world.renderer.convertToClipSpace()])
    print([m for m in world.renderer.convertToNDC()])
    print([m for m in world.renderer.convertToScreen()])
    
    def reRender():
        world.renderer.screen.canvas.delete("all")
        world.renderer.convertToViewSpace()
        world.renderer.convertToClipSpace()
        world.renderer.convertToNDC()
        screenModel = world.renderer.convertToScreen()[0]
        
        for point in screenModel["vertices"]:
            world.renderer.screen.dot(*point)
                    
            for face in screenModel["faces"]:
                idx1 = face[0] - 1
                idx2 = face[1] - 1
                idx3 = face[2] - 1
                
                vertex1 = screenModel["vertices"][idx1]
                vertex2 = screenModel["vertices"][idx2]
                vertex3 = screenModel["vertices"][idx3]
                
                world.renderer.screen.line(*vertex1, *vertex2)
                world.renderer.screen.line(*vertex2, *vertex3)
                world.renderer.screen.line(*vertex3, *vertex1)
    
    def draw():
        reRender()
        world.renderer.screen.canvas.after(20, draw)

    draw()
    world.renderer.screen.window.mainloop()
        
        