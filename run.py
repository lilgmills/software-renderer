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

    
        