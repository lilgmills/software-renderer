import tkinter as tk
from PIL import Image, ImageTk

class Viewport:
    def __init__(self, W=1280, H=720):
        self.W = W
        self.H = H
        
        self.window = tk.Tk()
        self.window.geometry("{}x{}".format(self.W, self.H))
        
        
        imageFilename = "images\\1280.jpg"
        
        self.pil_image = Image.open(imageFilename)
        self.bg_image = self.pil_image.resize((self.W, self.H), Image.Resampling.LANCZOS)
        self.tk_image = ImageTk.PhotoImage(self.bg_image)
        
        self.canvas = tk.Canvas(self.window, width=self.W, height=self.H,bd=0,highlightthickness=0)
        self.canvas.place(x=0,y=0)
        
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_image)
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