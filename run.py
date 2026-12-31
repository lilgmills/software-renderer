from worldsimulation import *
from gem import gem
from mtl import mtl
from model import Model
from material import Material
from cliptest import cliptest


if __name__=="__main__":
    models = [
        {
            "object": Model(gem()),
            "material":Material(mtl())
        }
        
    ]
    
    # models = [
    #     Model(cliptest(), origin=(0,0,0), normals=[], centers=[])
    # ]
    world = World(*models)

    
        