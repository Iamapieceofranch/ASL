print("Python is working!")
import tkinter as tk
root = tk.Tk()
root.title("Test")
root.geometry("200x100")
tk.Label(root, text="Tkinter works!").pack(pady=20)
root.mainloop()