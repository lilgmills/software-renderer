from math import pi as PI
from math import sin, cos

class GemMesh:
    def __init__(self, dims={"d1":13,"d2":11,"d3":7,"h1":5,"h2":2,"h3":1}):
        self.N = 9
        self.d1 = dims["d1"]
        self.d2 = dims["d2"]
        self.d3 = dims["d3"]
        self.h1 = dims["h1"]
        self.h2 = dims["h2"]
        self.h3 = dims["h3"]
        
        self.r1 = self.d1/2
        self.r2 = self.d2/2
        self.r3 = self.d3/2
        
        self.origin = (0,0,0)
        
        self.peak = (0, self.h1+self.h2+self.h3,0)
        
    def listOfVertices(self):
        lowerVerts = []
        # y is up, x is right
        # z comes out of the screen
        # all of the circles are being drawn in the xz plane, and when viewed from above, as theta increases from 0, z decreases
        r = self.r1
        y = self.h1
        for index in range(self.N):
            currentTheta = 2*PI/self.N * index
            xCoord = r * cos(currentTheta)
            zCoord = r * -sin(currentTheta)
            lowerVerts.append((xCoord, y, zCoord))
            
        midVerts = []
        # we start at half the original angle and increase by 2PI/N each time
        # the vertices (of the second layer only) will be offset by half of one of the nonagon's central angles
        r = self.r2
        y = self.h1 + self.h2
        for index in range(self.N):
            currentTheta = PI/self.N + 2*PI/self.N * index
            xCoord = r * cos(currentTheta)
            zCoord = r * -sin(currentTheta)
            midVerts.append((xCoord, y, zCoord))
            
        upperVerts = []
        r = self.r3
        y = self.h1 + self.h2 + self.h3
        
        for index in range(self.N):
            currentTheta = 2*PI/self.N * index
            xCoord = r * cos(currentTheta)
            zCoord = r * -sin(currentTheta)
            upperVerts.append((xCoord, y, zCoord))
        
        listOfVerts = [self.origin] + lowerVerts + midVerts + upperVerts + [self.peak]
        return listOfVerts
    
    def listOfFaces(self):
        N = self.N
        faces = []
        
        # bottom layer faces
        for j, k in zip(range(3, N+2), range(2, N+1)):
            faces.append([1, j, k])
        faces.append([1, 2, N+1])
        
        # lower layer faces, lower triangles
        for i, j, k in zip(range(2, N+1), range(3, N+2), range(N+2, 2*N+1)):
            faces.append([i, j, k])
        faces.append([N+1, 2, 2*N+1])
        
        # lower layer faces, upper triangles
        for i, j, k in zip(range(N+2, 2*N+1), range(3, N+2), range(N+3, 2*N+2)):
            faces.append([i, j, k])
        faces.append([2*N+1, 2, N+2])
        
        # upper layer faces, lower triangles
        for i, j, k in zip(range(N+2, 2*N+1), range(N+3, 2*N+2), range(2*N+3, 3*N+2)):
            faces.append([i, j, k])
        faces.append([2*N+1, N+2, 2*N+2])
        
        # upper layer faces, upper triangles
        for i, j, k in zip(range(2*N+2, 3*N+1), range(N+2, 2*N+1), range(2*N+3, 3*N+2)):
            faces.append([i, j, k])
        faces.append([3*N+1, 2*N+1, 2*N+2])
        
        # top faces
        for j, k in zip(range(2*N+2, 3*N), range(2*N+3,3*N+1)):
            faces.append([3*N+2, j, k])
        faces.append([3*N+2, 3*N+1,2*N+2])
        
        # # top faces
        # floorHalf = N//2
        # for i, j, k in zip(range(2*N+2, (2*N+2)+floorHalf), range(2*N+3, (2*N+3)+floorHalf), range(3*N-2,3*N-2+(floorHalf))[::-1]):
        #     faces.append([i, j, k])
            
        # for i, j, k in zip(range(2*N+3, (2*N+3) + (floorHalf-1)), range(3*N-2, 3*N-2+(floorHalf-1))[::-1], range(3*N-1,3*N-1+(floorHalf-1))[::-1]):
        #     faces.append([i, j, k])       
        '''f 1 3 2
f 1 4 3
f 1 5 4
f 1 6 5
f 1 7 6
f 1 8 7
f 1 9 8
f 1 10 9
f 1 2 10

f 2 3 11
f 3 4 12
f 4 5 13
f 5 6 14
f 6 7 15
f 7 8 16
f 8 9 17
f 9 10 18
f 10 2 19

f 11 3 12
f 12 4 13
f 13 5 14
f 14 6 15
f 15 7 16
f 16 8 17
f 17 9 18
f 18 10 19
f 19 2 11

f 11 12 21
f 12 13 22
f 13 14 23
f 14 15 24
f 15 16 25
f 16 17 26
f 17 18 27
f 18 19 28
f 19 11 20

f 20 11 21
f 21 12 22
f 22 13 23
f 23 14 24
f 24 15 25
f 25 16 26
f 26 17 27
f 27 18 28
f 28 19 20

f 20 21 28
f 21 22 27
f 22 23 26
f 23 24 25

f 21 27 28
f 22 26 27
f 23 25 26
'''
        return faces

def main():
    # calculates vertex data and face data for a cut gem
    # used in generatemesh.py for emitting final obj file
    
    gem = GemMesh()
    return gem

if __name__ == "__main__":
    main()
    