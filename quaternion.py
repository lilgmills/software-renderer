from math import sqrt

class Quaternion:
    def __init__(self, w, ux, uy, uz):
        self.w = w
        self.ux = ux
        self.uy = uy
        self.uz = uz
        
    def length(self):
        return sqrt(sum([self.w**2, self.ux**2, self.uy**2, self.uz**2]))
    
    def inverse(self):
        return self.conjugate().scale(1/self.length()**2)
    
    def conjugate(self):
        w, x, y, z = self.w, self.ux, self.uy, self.uz
        return Quaternion(w, -x, -y, -z)
    
    def normalize(self):   
        return self.scale(1/self.length())
    
    def scale(self, f):
        w, x, y, z = self.w, self.ux, self.uy, self.uz
        return Quaternion(w*f, x*f, y*f, z*f)
    
    def asList(self):
        return [self.w, self.ux, self.uy, self.uz]
    
def qMult(q1, q2):
    w1, w2 = q1.w, q2.w
    
    x1, y1, z1 = q1.ux, q1.uy, q1.uz 
    x2, y2, z2 = q2.ux, q2.uy, q2.uz 
    
    newW = w1*w2 - x1*x2 - y1*y2 - z1*z2
    newX = w1*x2 + x1*w2 + y1*z2 - z1*y2
    newY = w1*y2 - x1*z2 + y1*w2 + z1*x2
    newZ = w1*z2 + x1*y2 - y1*x2 + z1*w2
    
    return Quaternion(newW, newX, newY, newZ)
    
def invConjugation(v, q):
    # returns q* v q
    # "conjugate v by q"
    return qMult(q.conjugate(), qMult(v, q))


def conjugation(v, q):
    return qMult(q, qMult(v, q.conjugate()))