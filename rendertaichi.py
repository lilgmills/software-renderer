from adaptrender import AdaptRenderer
from screentaichi import Viewport
from controllertaichi import on_key_press

class RendererTaichi(AdaptRenderer):
    def __init__(self, camera, *models):
        super().__init__(camera, *models)
        
        self.screen = Viewport()
        
        
        

        while self.screen.window.running:
            self.screen.canvas.set_background_color((0.1, 0.1, 0.15))
            
            self.screen.draw2DPrimitives()
            
            self.screen.window.show()
            
            while self.screen.pressKeyEvent():
                handler = on_key_press(camera)
                handler(self.screen.window.event)
                print(self.screen.window.event.key)