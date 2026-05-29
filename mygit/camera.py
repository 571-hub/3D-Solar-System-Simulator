import numpy as np
import math
import glfw
from OpenGL.GLU import *
from settings import *

def process_input(window):
    global camera_pos, camera_front, camera_up, right_mouse_pressed, speed
    
    if right_mouse_pressed:
        if glfw.get_key(window, glfw.KEY_W) == glfw.PRESS:
            camera_pos += speed * camera_front
        if glfw.get_key(window, glfw.KEY_S) == glfw.PRESS:
            camera_pos -= speed * camera_front
        if glfw.get_key(window, glfw.KEY_A) == glfw.PRESS:
            camera_pos -= np.cross(camera_front, camera_up) * speed
        if glfw.get_key(window, glfw.KEY_D) == glfw.PRESS:
            camera_pos += np.cross(camera_front, camera_up) * speed

def mouse_move_callback(window, xpos, ypos):
    global last_x, last_y, yaw, pitch, first_mouse, camera_front, right_mouse_pressed, sensitivity
    
    if not right_mouse_pressed:
        return
    
    if first_mouse:
        last_x, last_y = xpos, ypos
        first_mouse = False

    xoffset = (xpos - last_x) * sensitivity
    yoffset = (last_y - ypos) * sensitivity
    last_x, last_y = xpos, ypos

    yaw += xoffset
    pitch += yoffset

    pitch = max(-89.0, min(89.0, pitch))

    direction = np.array([
        math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)),
        math.sin(math.radians(pitch)),
        math.sin(math.radians(yaw)) * math.cos(math.radians(pitch))
    ])
    camera_front[:] = direction / np.linalg.norm(direction)

def mouse_button_callback(window, button, action, mods):
    global right_mouse_pressed, first_mouse
    
    if button == glfw.MOUSE_BUTTON_RIGHT:
        if action == glfw.PRESS:
            right_mouse_pressed = True
            glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_DISABLED)
            first_mouse = True
        elif action == glfw.RELEASE:
            right_mouse_pressed = False
            glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_NORMAL)