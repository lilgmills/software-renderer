from math import sqrt

def normal(vertex1, vertex2, vertex3):
    e1 = [v2 - v1 for v1, v2 in zip(vertex1, vertex2)]
    e2 = [v3 - v1 for v1, v3 in zip(vertex1, vertex3)]
    cross = [
        e1[1]*e2[2] - e1[2]*e2[1],
        e1[2]*e2[0] - e1[0]*e2[2],
        e1[0]*e2[1] - e1[1]*e2[0]
    ]
    def length(v):
        return sqrt(sum(el**2 for el in v))
    L = length(cross)
    return [comp/L for comp in cross]
    
    
    