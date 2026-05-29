import numpy as np

WIDTH, HEIGHT = 2000, 1400

camera_pos = np.array([0.0, 0.0, 20.0], dtype=np.float32)
camera_front = np.array([0.0, 0.0, -1.0], dtype=np.float32)
camera_up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
yaw, pitch = -90.0, 0.0
last_x, last_y = WIDTH / 2, HEIGHT / 2
first_mouse = True
right_mouse_pressed = False

orbit_radius = 5.79
orbit_angle = 0.0
orbit_speed = 0.0008
planet_rotation_angle = 0.0
planet_rotation_speed = 0.0041
sun_rotation_angle = 0.0
sun_rotation_speed = 0.0004

speed = 0.05
sensitivity = 0.1

fps = 0
last_time = 0
frame_count = 0

class DisplaySettings:
    show_gravity_grid = False
    show_orbit_path = False
    show_hitbox = False
    show_aim = False

display = DisplaySettings()

sun_radius = 1.4
mercury_radius = sun_radius * 0.0049