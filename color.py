class Color:
    def __init__(self,r,g,b):
        if (r < 0 or g < 0 or b < 0):
            raise ValueError("Cannot initialize color with channel out of range 0-255: ({},{},{})".format(r, g, b))
        if (r > 255 or g > 255 or b > 255):
            raise ValueError("Cannot initialize color with channel out of range 0-255: ({},{},{})".format(r, g, b))         
        self.r = int(r)
        self.g = int(g)
        self.b = int(b)
        self.x = self.hex()
        
    def hex(self):
        r = self.r
        g = self.g
        b = self.b
        return f"#{r:02x}{g:02x}{b:02x}"