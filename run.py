from worldsimulation import *
from gem import gem
from model import Model
from cliptest import cliptest

if __name__=="__main__":
    # models = [
    #     Model(gem(), origin=(0,0,6.5*i), normals=[], centers=[])
    # for i in range(-1, 2, 2)
    # ]
    
    models = [
        Model(cliptest(), origin=(0,0,0), normals=[], centers=[])
    ]
    world = World(*models)

    
        