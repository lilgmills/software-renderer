from color import Color

class Material:
    def __init__(self, data):
        self.ambient = Color(*tuple(255*float(val) for val in data["ambient"]))
        self.diffuse = Color(*tuple(255*float(val) for val in data["diffuse"]))
        self.specular = Color(*tuple(255*float(val) for val in data["specular"]))
        self.exponent = int(data["exponent"])
        self.illum = data["illum"]