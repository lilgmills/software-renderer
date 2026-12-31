from worldsimulation import *
from gem import gem
from mtl import mtl
from model import Model
from material import Material
from cliptest import cliptest
from sys import argv


def main(*args):
    models = [
        {
            "object": Model(gem()),
            "material":Material(mtl())
        }
    ]
    
    # models = [
    #     Model(cliptest(), origin=(0,0,0), normals=[], centers=[])
    # ]
    if len(args) > 1:
        if args[1] == "taichi":
            world = World(*models, renderer="taichi")
    else:
        world = World(*models, renderer=None)

if __name__=="__main__":
    main(*argv)

    
        