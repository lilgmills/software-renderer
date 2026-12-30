class Model:
    def __init__(self, objData, origin=(0,0,0), normals=[], centers=[], parent=None):
        self.origin=origin
        self.name = objData["name"]
        self.vertices = objData["vertices"]
        self.faces = objData["faces"]
        self.normals = normals
        self.centers = centers
        self.tempVertices = []
        self.tempFaces = []
        self.tempNormals = []
        self.tempCenters = []
        self.vertexCache = set()
        # self.culledNormals = []
        # self.culledCenters = []
        if parent == None:
            self.worldModel = Model(objData, origin=origin, normals=normals, centers=centers, parent=self)
            self.viewModel = Model(objData, origin=origin, normals=normals, centers=centers, parent=self)
            self.culledModel = Model(objData, origin=origin, normals=normals, centers=centers, parent=self)
            self.clipSpaceModel = Model(objData, origin=origin, normals=normals, centers=centers, parent=self)
            #  self.clippedModel = Model(objData, origin=(0,0,0), normals=normals, centers=centers, parent=self)
            self.ndcModel = Model(objData, origin=origin, normals=normals, centers=centers, parent=self)
            self.screenModel = Model(objData, origin=origin, normals=normals, centers=centers, parent=self)
        
        
        