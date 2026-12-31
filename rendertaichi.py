from adaptrender import AdaptRenderer
from screentaichi import Viewport
from controllertaichi import on_key_press

class RendererTaichi(AdaptRenderer):
    def __init__(self, camera, *models):
        super().__init__(camera, *models)
        
        self.screen = Viewport()

        while self.screen.gui.running:
                       
            self.render()
            
            self.screen.gui.show()
            
            while self.screen.pressKeyEvent():
                handler = on_key_press(camera, self.screen.isPressed)
                handler(self.screen.gui.event)
                # print(self.screen.gui.event.key)
               
    def render(self):
        self.screen.create_image()