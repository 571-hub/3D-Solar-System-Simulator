import glfw
import time
import numpy as np
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
from settings import *
from camera import process_input, mouse_move_callback, mouse_button_callback
from objects import draw_sphere, draw_hitbox, draw_stars, draw_gravity_grid, draw_orbit_path
from ui import (
    render_text_2d, orbit_slider, planet_rotation_slider, sun_rotation_slider,
    set_window, handle_button_click, handle_slider_click, handle_object_selection,
    selected_object, handle_hover, gravity_button, orbit_button, hitbox_button,
    info_panel, end_window_drag
)

def mouse_button_callback_wrapper(window, button, action, mods):
    mouse_button_callback(window, button, action, mods)
    
    if button == glfw.MOUSE_BUTTON_LEFT:
        x, y = glfw.get_cursor_pos(window)
        
        if action == glfw.PRESS:
            if handle_button_click(x, y):
                return
            
            if handle_slider_click(x, y):
                return
            
            handle_object_selection(x, y)
        
        elif action == glfw.RELEASE:
            orbit_slider.end_drag()
            planet_rotation_slider.end_drag()
            sun_rotation_slider.end_drag()
            end_window_drag()

def cursor_pos_callback(window, x, y):
    handle_hover(x, y)
    mouse_move_callback(window, x, y)

def main():
    global orbit_angle, fps, last_time, frame_count, planet_rotation_angle, sun_rotation_angle, window
    global orbit_speed, planet_rotation_speed, sun_rotation_speed
    
    if not glfw.init():
        return

    window = glfw.create_window(WIDTH, HEIGHT, "3D Solar System Simulator v1.0.3", None, None)
    if not window:
        glfw.terminate()
        return

    glfw.make_context_current(window)
    glfw.set_cursor_pos_callback(window, cursor_pos_callback)
    glfw.set_mouse_button_callback(window, mouse_button_callback_wrapper)
    glfw.set_input_mode(window, glfw.CURSOR, glfw.CURSOR_NORMAL)

    set_window(window)

    glEnable(GL_DEPTH_TEST)
    glutInit()
    from utils import setup_lighting
    setup_lighting()

    from utils import load_texture
    sun_texture = load_texture("textures/Sun.jpg")
    mercury_texture = load_texture("textures/Mercury.jpg")

    orbit_slider.value = orbit_speed
    planet_rotation_slider.value = planet_rotation_speed
    sun_rotation_slider.value = sun_rotation_speed

    last_time = time.time()
    frame_count = 0
    fps = 0

    while not glfw.window_should_close(window):
        current_time = time.time()
        frame_count += 1
        if current_time - last_time >= 1.0:
            fps = frame_count
            frame_count = 0
            last_time = current_time

        process_input(window)

        orbit_speed = orbit_slider.value
        planet_rotation_speed = planet_rotation_slider.value
        sun_rotation_speed = sun_rotation_slider.value

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glClearColor(0.0, 0.0, 0.0, 1.0)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45, WIDTH / HEIGHT, 0.1, 1000.0)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        gluLookAt(*camera_pos, *(camera_pos + camera_front), *camera_up)

        draw_stars()

        sun_rotation_angle += sun_rotation_speed
        if sun_rotation_angle > 360:
            sun_rotation_angle -= 360

        glPushMatrix()
        glTranslatef(0, 0, 0)
        glRotatef(sun_rotation_angle, 0, 1, 0)
        draw_sphere(sun_radius, texture_id=sun_texture, is_sun=True)
        if display.show_hitbox:
            draw_hitbox(sun_radius, "Sun")
        glPopMatrix()

        orbit_angle += orbit_speed
        planet_x = orbit_radius * math.cos(orbit_angle)
        planet_z = orbit_radius * math.sin(orbit_angle)
        planet_y = 0

        planet_rotation_angle += planet_rotation_speed
        if planet_rotation_angle > 360:
            planet_rotation_angle -= 360

        glPushMatrix()
        glTranslatef(planet_x, planet_y, planet_z)
        glRotatef(planet_rotation_angle, 0, 1, 0)
        glRotatef(2.0, 1, 0, 0)
        draw_sphere(mercury_radius, texture_id=mercury_texture, is_planet=True)
        if display.show_hitbox:
            draw_hitbox(mercury_radius, "Mercury")
        glPopMatrix()

        if display.show_gravity_grid:
            draw_gravity_grid()

        if display.show_orbit_path:
            draw_orbit_path()

        # UI Rendering
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, WIDTH, 0, HEIGHT)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        render_text_2d(f"FPS: {fps}", WIDTH - 120, HEIGHT - 40, 
                      (0.0, 1.0, 0.0) if fps >= 30 else (1.0, 0.0, 0.0))

        gravity_button.draw()
        orbit_button.draw()
        hitbox_button.draw()
        orbit_slider.draw()
        planet_rotation_slider.draw()
        sun_rotation_slider.draw()
        
        info_panel.draw(selected_object)

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

        glfw.swap_buffers(window)
        glfw.poll_events()

    glfw.terminate()

if __name__ == "__main__":
    main()