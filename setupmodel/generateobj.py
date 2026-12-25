from creategemmodel import GemMesh

def main():
    
    # emits an .obj file in gem.obj
    # the mesh to be generated is a symmetrical gem.
    # the polyhedron's topology is hard coded but certain dimensions can be manually set
    
    # the faces are saved with counterclockwise winding of indices of vertices
    
    objectName = "gem"
    outputFilename = "gem.obj"
    
    gemMesh = GemMesh()
    objectNameHeader = "o {}".format(objectName)
    lines = ["{}\n".format(objectNameHeader)]
    for v in gemMesh.listOfVertices():
        lines.append("v {} {} {}\n".format(*v))
    
    for f in gemMesh.listOfFaces():
        lines.append("f {} {} {}\n".format(*f))
    with open(outputFilename, "w+") as writeFile:
        writeFile.writelines(lines)
    
    return

if __name__ == "__main__":
    main()