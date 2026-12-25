import tkinter as tk

class Viewport:
    def __init__(self, W=1280, H=720):
        self.W = W
        self.H = H
        
        self.window = tk.Tk()
        self.window.geometry("{}x{}".format(self.W + 20, self.H + 20))
        
        self.canvas = tk.Canvas(self.window, bg="white", width=self.W, height=self.H)
        self.canvas.pack(pady=10)
        
        self.canvas.focus_set()
    
        
    def dot(self, x, y, dotColor="#AD1698"):
        self.canvas.create_oval(x, self.H-y, x+1, self.H-y-1, fill=dotColor)
        
        
    def line(self, x1, y1, x2, y2, lineColor="#AD1698"):
        self.canvas.create_line(x1, self.H-y1, x2, self.H-y2, fill=lineColor)
        
    def tri(self, v1, v2, v3, faceColor="#AD1698"):
        v1 = [v1[0], self.H - v1[1]]
        v2 = [v2[0], self.H - v2[1]]
        v3 = [v3[0], self.H - v3[1]]
        self.canvas.create_polygon(*v1, *v2, *v3, fill=faceColor)