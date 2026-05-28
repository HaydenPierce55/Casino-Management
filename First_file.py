#this is a new file and our first git commit 
#yoooo
#this is our code
import tkinter as tk

print("Hello, World!")
root = tk.Tk()

root.geometry("800x500") #size of window

root.title("Casino Management") #creates title for window

label = tk.Label(root, text="Casino Management", font =('Arial', 18))
label.pack(padx=20, pady=20)

textbox = tk.Text(root, height=3, font =('Arial', 16))
textbox.pack(padx=20)

myentry = tk.Entry(root)
myentry.pack()

button = tk.Button(root, text="Click Me!", font=('Arial', 18))
button.pack()

root.mainloop()