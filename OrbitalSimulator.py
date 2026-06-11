import tkinter as tk
from tkinter import messagebox
import turtle
import math

root = tk.Tk()
root.geometry("850x550")  
root.title("N-Body Gravity Physics Engine")
root.resizable(False, False)

bodies, canvas, screen, is_simulating = [], None, None, False  

locationx = tk.IntVar(value=0)
locationy = tk.IntVar(value=0)
planet_mass = tk.IntVar(value=100)
planet_vx = tk.DoubleVar(value=0.0)
planet_vy = tk.DoubleVar(value=0.0)

sat_x = tk.IntVar(value=0)
sat_y = tk.IntVar(value=150)
sat_mass = tk.IntVar(value=1) 
sat_vx = tk.DoubleVar(value=6.0)  
sat_vy = tk.DoubleVar(value=0.0)  
time_scale = tk.IntVar(value=1.0)

G, BASE_DT = 1.0, 0.1

def planetdefine():
    label.destroy()
    button.destroy()
    
    left_frame = tk.Frame(root, width=280)
    left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
    left_frame.pack_propagate(False)
    
    right_frame = tk.Frame(root)
    right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    tk.Label(left_frame, text="Step 1: Add Planets", font=("arial", 11, "bold")).pack(pady=2, anchor=tk.W)
    frame_p_pos = tk.Frame(left_frame)
    frame_p_pos.pack(fill=tk.X, pady=2)
    for txt, var in [("X:", locationx), ("Y:", locationy), ("Mass:", planet_mass)]:
        tk.Label(frame_p_pos, text=txt, width=5 if txt=="Mass:" else 3, anchor=tk.W).pack(side=tk.LEFT)
        tk.Entry(frame_p_pos, font=("arial", 10), textvariable=var, width=5).pack(side=tk.LEFT, padx=2)
        
    frame_p_vel = tk.Frame(left_frame)
    frame_p_vel.pack(fill=tk.X, pady=2)
    for txt, var in [("Vel X:", planet_vx), ("Vel Y:", planet_vy)]:
        tk.Label(frame_p_vel, text=txt, width=6, anchor=tk.W).pack(side=tk.LEFT)
        tk.Entry(frame_p_vel, font=("arial", 10), textvariable=var, width=5).pack(side=tk.LEFT, padx=2)
        
    tk.Button(left_frame, text="Add Planet", font=("arial", 10, "bold"), bg="#d1e7dd", command=planetcreate).pack(pady=5, fill=tk.X)
    tk.Frame(left_frame, height=2, bd=1, relief=tk.SUNKEN).pack(fill=tk.X, pady=8)
    
    tk.Label(left_frame, text="Step 2: Launch Satellite", font=("arial", 11, "bold")).pack(pady=2, anchor=tk.W)
    frame_s_pos = tk.Frame(left_frame)
    frame_s_pos.pack(fill=tk.X, pady=2)
    for txt, var in [("X:", sat_x), ("Y:", sat_y), ("Mass:", sat_mass)]:
        tk.Label(frame_s_pos, text=txt, width=5 if txt=="Mass:" else 3, anchor=tk.W).pack(side=tk.LEFT)
        tk.Entry(frame_s_pos, font=("arial", 10), textvariable=var, width=5).pack(side=tk.LEFT, padx=2)
        
    frame_s_vel = tk.Frame(left_frame)
    frame_s_vel.pack(fill=tk.X, pady=2)
    for txt, var in [("Vel X:", sat_vx), ("Vel Y:", sat_vy)]:
        tk.Label(frame_s_vel, text=txt, width=6, anchor=tk.W).pack(side=tk.LEFT)
        tk.Entry(frame_s_vel, font=("arial", 10), textvariable=var, width=5).pack(side=tk.LEFT, padx=2)
        
    frame_time = tk.Frame(left_frame)
    frame_time.pack(fill=tk.X, pady=6)
    tk.Label(frame_time, text="Time Scale:", width=10, anchor=tk.W).pack(side=tk.LEFT)
    tk.Entry(frame_time, font=("arial", 10), textvariable=time_scale, width=6).pack(side=tk.LEFT, padx=2)

    tk.Button(left_frame, text="Launch Simulation", font=("arial", 11, "bold"), bg="#cff4fc", command=satellitecreate).pack(pady=5, fill=tk.X)
    
    global canvas, screen
    canvas = tk.Canvas(right_frame, width=530, height=480, bg="white", highlightthickness=1, highlightbackground="black")
    canvas.pack(fill=tk.BOTH, expand=True)
    screen = turtle.TurtleScreen(canvas)
    screen.tracer(0) 

def get_radius(mass, is_satellite):
    if is_satellite and mass <= 1: return 3
    d = max(8, min(40, int(mass // 10))) if not is_satellite else max(4, min(20, int(mass // 2)))
    return d / 2

def planetcreate():
    try:
        x, y, m, vx, vy = float(locationx.get()), float(locationy.get()), float(planet_mass.get()), float(planet_vx.get()), float(planet_vy.get())
        if m <= 0: return messagebox.showerror("Error", "Mass must be greater than 0.")
        t = turtle.RawTurtle(screen)
        t.penup()
        t.goto(x, y)
        t.shape("circle")
        t.turtlesize(get_radius(m, False) / 10) 
        t.color("black")
        bodies.append({"turtle": t, "x": x, "y": y, "vx": vx, "vy": vy, "mass": m, "is_satellite": False})
        screen.update()
    except ValueError: messagebox.showerror("Invalid Input", "Check coordinates and numbers.")

def satellitecreate():
    global is_simulating, bodies
    if not any(not b["is_satellite"] for b in bodies): return messagebox.showwarning("No Planets", "Add at least one planet first!")
    try:
        active = []
        for b in bodies:
            if b["is_satellite"]:
                b["turtle"].clear(); b["turtle"].hideturtle(); del b["turtle"]
            else: active.append(b)
        bodies = active
        x, y, m, vx, vy, ts = float(sat_x.get()), float(sat_y.get()), float(sat_mass.get()), float(sat_vx.get()), float(sat_vy.get()), float(time_scale.get())
        if ts <= 0 or m <= 0: return messagebox.showerror("Error", "Mass and Time Scale must be > 0.")
        t = turtle.RawTurtle(screen)
        t.penup(); t.goto(x, y); t.pendown() 
        t.shape("circle"); t.turtlesize(get_radius(m, True) / 10); t.color("red")
        bodies.append({"turtle": t, "x": x, "y": y, "vx": vx, "vy": vy, "mass": m, "is_satellite": True})
        if not is_simulating: is_simulating = True; update_physics()
    except ValueError: messagebox.showerror("Invalid Input", "Check satellite or time scale numbers.")

def update_physics():
    global is_simulating, bodies
    if not is_simulating: return
    try: dt = BASE_DT * float(time_scale.get())
    except ValueError: dt = BASE_DT
    num_bodies = len(bodies)
    accelerations = [{"ax": 0.0, "ay": 0.0} for _ in bodies]
    dead_bodies = set()
    satellite_destroyed = False
    max_x, max_y = canvas.winfo_width() / 2, canvas.winfo_height() / 2
    
    for i in range(num_bodies):
        if i in dead_bodies: continue
        for j in range(i + 1, num_bodies):
            if j in dead_bodies: continue
            b1, b2 = bodies[i], bodies[j]
            dx, dy = b2["x"] - b1["x"], b2["y"] - b1["y"]
            dist_sq = dx**2 + dy**2
            dist = math.sqrt(dist_sq)
            r1, r2 = get_radius(b1["mass"], b1["is_satellite"]), get_radius(b2["mass"], b2["is_satellite"])
            
            if dist < (r1 + r2):
                if b1["is_satellite"] or b2["is_satellite"]: satellite_destroyed = True
                large, small = (i, j) if b1["mass"] >= b2["mass"] else (j, i)
                bl, bs = bodies[large], bodies[small]
                tot_m = bl["mass"] + bs["mass"]
                bl["vx"] = (bl["vx"] * bl["mass"] + bs["vx"] * bs["mass"]) / tot_m
                bl["vy"] = (bl["vy"] * bl["mass"] + bs["vy"] * bs["mass"]) / tot_m
                bl["mass"] = tot_m
                bl["turtle"].turtlesize(get_radius(tot_m, bl["is_satellite"]) / 10)
                dead_bodies.add(small)
                continue
            mag1 = (G * b2["mass"]) / dist_sq
            accelerations[i]["ax"] += mag1 * (dx / dist)
            accelerations[i]["ay"] += mag1 * (dy / dist)
            mag2 = (G * b1["mass"]) / dist_sq
            accelerations[j]["ax"] -= mag2 * (dx / dist)
            accelerations[j]["ay"] -= mag2 * (dy / dist)

    if dead_bodies:
        active = []
        for idx, b in enumerate(bodies):
            if idx in dead_bodies: b["turtle"].clear(); b["turtle"].hideturtle(); del b["turtle"]
            else: active.append(b)
        bodies = active
        
    for i, b in enumerate(bodies):
        if i >= len(accelerations): break
        b["vx"] += accelerations[i]["ax"] * dt
        b["vy"] += accelerations[i]["ay"] * dt
        b["x"] += b["vx"] * dt
        b["y"] += b["vy"] * dt
        b["turtle"].goto(b["x"], b["y"])
        if b["is_satellite"] and (abs(b["x"]) > max_x or abs(b["y"]) > max_y): satellite_destroyed = True

    screen.update()
    if satellite_destroyed:
        is_simulating = False
        messagebox.showinfo("Simulation Stopped", "Satellite went off-screen or collided!")
        return
    root.after(10, update_physics)

label = tk.Label(root, text="N-Body Gravity Engine", font=("arial", 18, "bold"))
label.pack(pady=20)
button = tk.Button(root, text="Start Configuration", font=("arial", 14), command=planetdefine)
button.pack(pady=10)

root.mainloop()
