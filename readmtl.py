def readMtl(mtlFilename):
    data = {
                "name" : [],
                "ambient" : [],
                "diffuse" : [],
                "specular": [],
                "exponent": None,
                "illum": None
            }
    lineType = {"newmtl" : "name", "Ka" : "ambient", "Kd" : "diffuse", "Ks" : "specular", "Ns" : "exponent", "illum" : "illum"}
    
    with open(mtlFilename) as readFile:    
        for line in readFile.readlines():
            splitLine = line.split(" ")
            
            if splitLine[0] not in lineType:
                continue
            type = lineType[splitLine[0]]
            if type == "name":
                data[type] = splitLine[1]
            if type == "ambient" or type == "diffuse" or type == "specular":
                data[type] = splitLine[1:]
            if type == "exponent":
                data[type] = splitLine[1]
            if type == "illum":
                data[type] = splitLine[1]
    return data