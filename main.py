from math import pi as PI
from math import sin, cos
from math import sqrt

from tkinter import *


class Screen:
    def __init__(self, width=400, height=300):
        self.width = width
        self.height = height

class Model:
    def __init__(self):
        self.color = "ad1698"
        self.HSLcolor = [308.3, 87.3, 67.8]
        self.dims = {
            "d1" : 13,
            "d2" : 11,
            "d3" : 7,
            "h1" : 5,
            "h2" : 2,
            "h3" : 1,
            "N" : 9
            }
        self.dims["r1"] = self.dims["d1"]/2
        self.dims["r2"] = self.dims["d2"]/2
        self.dims["r3"] = self.dims["d3"]/2
        self.geometry = {
            "bottom_vertex" : [0,0,-self.dims["h1"]],
            "low_layer_vertices" : [[self.dims["r1"]*cos(n*2*PI/9), self.dims["r1"]*sin(n*2*PI/9), 0] for n in range(self.dims["N"])],
            "mid_layer_vertices" : [[self.dims["r2"]*cos(n*2*PI/9 + PI/9), self.dims["r2"]*sin(n*2*PI/9 + PI/9), self.dims["h2"]] for n in range(self.dims["N"])],
            "top_layer_vertices" : [[self.dims["r3"]*cos(n*2*PI/9), self.dims["r3"]*sin(n*2*PI/9), self.dims["h2"] + self.dims["h3"]] for n in range(self.dims["N"])]
            }
    def triangles(self):
        # return a flat 1D list. every 3 elements is a new position, and every 9 elements is a new triangle
        region1 = []
        for p2, p3 in zip(self.geometry["low_layer_vertices"], self.geometry["low_layer_vertices"][1:] + [self.geometry["low_layer_vertices"][0]]):
            p1 = self.geometry["bottom_vertex"]
            region1 += [[p1, p2, p3]]
        for 
        

class Camera:
    def __init__(self, position=[0, -20, 0], direction=[0, 1, 0], fov=PI/2, distance=1):
        self.position = position
        self.direction = direction
        self.fov = fov
        self.distance = distance
        
class Renderer:
    def __init__(self, screen, model, camera):
        self.screen = screen
        self.model = model
        self.camera = camera

    def drawframe():
        
            
class Simulation:
    def __init__(self, renderer, model):
        self.renderer = renderer
        self.model = model




def main():
    pass


if __name__ == "__main__":
    main()

    
