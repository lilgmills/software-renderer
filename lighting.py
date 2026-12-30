from color import Color
from normals import normal
from math import sqrt

class Lighting:
    def __init__(self, baseColor=(173,22,152)):
        self.baseColor = Color(*baseColor)
        self.lightDirection = (-sqrt(3)/3,sqrt(3)/3,sqrt(3)/3)
        self.diffuseLightColor = Color(235,176,226)
        self.specularHighlightColor = Color(255,255,255)
        
def interpolateColors(color1, color2, t):
    if(t < 0):
        raise ValueError("t parameter cannot be outside range 0-1: (t={})".format(t))
    if(t > 1):
        raise ValueError("t parameter cannot be outside range 0-1: (t={})".format(t))
    r1, r2 = color1.r, color2.r
    g1, g2 = color1.g, color2.g
    b1, b2 = color1.b, color2.b
    
    r = r1 + t*(r2-r1)
    g = g1 + t*(g2-g1)
    b = b1 + t*(b2-b1)
    return Color(r, g, b)
    
def normalize(vec):
    lengthOfVec = sqrt(sum(x**2 for x in vec))
    return [x/lengthOfVec for x in vec]
    
def vecAverage(n1, n2):
    return [x/2 for x in [m+n for m, n in zip(n1, n2)]]
        
def dotProduct(n1, n2):
    return sum(u*v for u, v in zip(n1, n2))

def diffuseLightIntensity(normal, lightDirection):
    return dotProduct(normal, normalize(lightDirection))
    
def specularLightIntensity(directionToCenter, lightDirection, normal):
    maxSpecularDirection = normalize(vecAverage(directionToCenter, normalize(lightDirection)))
    cosine = dotProduct(maxSpecularDirection, normal)
    return cosine