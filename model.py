class Model:
    def __init__(self, objData, origin=(0,0,0), normals=[], centers=[], depth = 0, parent=None):
        self.origin=origin
        self.name = objData["name"]
        self.vertices = objData["vertices"]
        self.faces = objData["faces"]
        self.normals = normals
        self.centers = centers
        self.culledNormals = []
        self.culledCenters = []
        if depth == 0:
            self.worldModel = Model(objData, origin=(0,0,0), normals=[], centers=[],depth=1, parent=self)
            self.viewModel = Model(objData, origin=(0,0,0), normals=[], centers=[],depth=1, parent=self)
            self.culledModel = Model(objData, origin=(0,0,0), normals=[], centers=[],depth=1, parent=self)
            self.clipSpaceModel = Model(objData, origin=(0,0,0), normals=[], centers=[],depth=1, parent=self)
            #  self.clippedModel = Model(objData, origin=(0,0,0), normals=[], centers=[],depth=1, parent=self)
            self.ndcModel = Model(objData, origin=(0,0,0), normals=[], centers=[],depth=1, parent=self)
            self.screenModel = Model(objData, origin=(0,0,0), normals=[], centers=[],depth=1, parent=self)
        
        
        