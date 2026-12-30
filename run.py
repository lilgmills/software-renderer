from worldsimulation import *
from gem import gem
from model import Model
from cliptest import cliptest

if __name__=="__main__":
    models = [
        Model(gem(), origin=(0,0,0), normals=[], centers=[])
    ]
    
    # models = [
    #     Model(cliptest(), origin=(0,0,0), normals=[], centers=[])
    # ]
    world = World(*models)

    
        