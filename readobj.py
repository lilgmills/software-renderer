def main():
    pass

def readObj(objFilename):
    data = {
                "name" : [],
                "vertices" : [],
                "faces" : [],
            }
    lineType = {"o" : "name", "v" : "vertices", "f" : "faces"}
    
    with open(objFilename) as readFile:    
        for line in readFile.readlines():
            if line[0] not in lineType:
                continue
            type = lineType[line[0]]
            if type == "name":
                data[type] = line[1:].strip()
            if type == "vertices":
                stringData = line[1:].strip()
                newVertex = tuple(float(val) for val in stringData.split(" "))
                data[type].append(tuple(newVertex))
            if type == "faces":
                stringData = line[1:].strip()
                newFace = tuple(int(val) for val in stringData.split(" "))
                data[type].append(newFace)
    return data

if __name__ == "__main__":
    main()