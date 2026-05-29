from OpenGL.GL import *
from OpenGL.GLUT import *
import glfw
import numpy as np
import math
from OpenGL.GLUT import GLUT_BITMAP_TIMES_ROMAN_24, glutBitmapCharacter, glutBitmapWidth
from OpenGL.GLU import gluOrtho2D, gluUnProject
from settings import *

# Глобальные переменные
_window = None
selected_object = None
additional_info = None
info_window_pos = [0, 0]
info_window_dragging = False
drag_offset = [0, 0]
object_buttons_visible = True
panel_collapsed = False

class Button:
    def __init__(self, x, y, width, height, text, setting_name=None, action=None, text_size=24):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.setting_name = setting_name
        self.action = action
        self.hovered = False
        self.clicked = False
        self.text_size = text_size
    
    def draw(self):
        glDisable(GL_LIGHTING)
        
        if self.setting_name and getattr(display, self.setting_name):
            glBegin(GL_QUADS)
            glColor3f(0.1, 0.3, 0.6)
            glVertex2f(self.x, self.y)
            glColor3f(0.2, 0.4, 0.8)
            glVertex2f(self.x + self.width, self.y)
            glColor3f(0.1, 0.3, 0.6)
            glVertex2f(self.x + self.width, self.y + self.height)
            glColor3f(0.0, 0.2, 0.5)
            glVertex2f(self.x, self.y + self.height)
            glEnd()
        elif self.clicked:
            glBegin(GL_QUADS)
            glColor3f(0.1, 0.3, 0.6)
            glVertex2f(self.x, self.y)
            glColor3f(0.2, 0.4, 0.8)
            glVertex2f(self.x + self.width, self.y)
            glColor3f(0.1, 0.3, 0.6)
            glVertex2f(self.x + self.width, self.y + self.height)
            glColor3f(0.0, 0.2, 0.5)
            glVertex2f(self.x, self.y + self.height)
            glEnd()
        elif self.hovered:
            glBegin(GL_QUADS)
            glColor3f(0.2, 0.2, 0.4)
            glVertex2f(self.x, self.y)
            glColor3f(0.3, 0.3, 0.6)
            glVertex2f(self.x + self.width, self.y)
            glColor3f(0.2, 0.2, 0.4)
            glVertex2f(self.x + self.width, self.y + self.height)
            glColor3f(0.1, 0.1, 0.3)
            glVertex2f(self.x, self.y + self.height)
            glEnd()
        else:
            glBegin(GL_QUADS)
            glColor3f(0.1, 0.1, 0.3)
            glVertex2f(self.x, self.y)
            glColor3f(0.2, 0.2, 0.4)
            glVertex2f(self.x + self.width, self.y)
            glColor3f(0.1, 0.1, 0.3)
            glVertex2f(self.x + self.width, self.y + self.height)
            glColor3f(0.0, 0.0, 0.2)
            glVertex2f(self.x, self.y + self.height)
            glEnd()
        
        border_color = (0.4, 0.6, 1.0) if self.hovered or self.clicked else (0.3, 0.5, 0.9)
        glColor3f(*border_color)
        glLineWidth(1.5)
        glBegin(GL_LINE_LOOP)
        glVertex2f(self.x, self.y)
        glVertex2f(self.x + self.width, self.y)
        glVertex2f(self.x + self.width, self.y + self.height)
        glVertex2f(self.x, self.y + self.height)
        glEnd()
        
        text_color = (0.8, 0.9, 1.0) if self.hovered or self.clicked else (0.6, 0.8, 1.0)
        text_y = self.y + (self.height - 18) // 2
        self.render_text(self.text, self.x + (self.width - self.text_width()) // 2, text_y, color=text_color)
        
        glEnable(GL_LIGHTING)
    
    def text_width(self):
        width = 0
        for char in self.text:
            width += glutBitmapWidth(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))
        return width
    
    def render_text(self, text, x, y, color=(1.0, 1.0, 1.0)):
        glColor3f(*color)
        glWindowPos2f(x, y)
        for char in text:
            glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))
    
    def is_clicked(self, x, y):
        return (self.x <= x <= self.x + self.width and 
                self.y <= y <= self.y + self.height)
    
    def check_hover(self, x, y):
        self.hovered = self.is_clicked(x, y)
        return self.hovered
    
    def trigger(self):
        if self.action:
            self.action()
        elif self.setting_name:
            current = getattr(display, self.setting_name)
            setattr(display, self.setting_name, not current)

class InfoPanel:
    def __init__(self):
        self.width = 380
        self.height = 280
        self.x = WIDTH - self.width - 20
        self.y = HEIGHT - self.height - 120
        self.object_buttons = []
        self.setup_ui()
        
        self.object_info = {
            "Sun": {
                "title": "Sun Information",
                "basic_info": [
                    "Type: G-type main-sequence star",
                    "Diameter: 1,392,700 km",
                    "Mass: 1.989 × 10³⁰ kg",
                    "Surface temp: 5,500°C",
                    "Rotation period: 25.4 days",
                    "Composition: 70% Hydrogen",
                    "28% Helium, 2% Metals"
                ],
                "additional_info": [
                    "The Sun is the star at the center of our solar system.",
                    "It accounts for about 99.86% of the total mass.",
                    "Its gravity holds the solar system together.",
                    "Energy is created in its core through nuclear fusion."
                ]
            },
            "Mercury": {
                "title": "Mercury Information",
                "basic_info": [
                    "Type: Terrestrial planet",
                    "Diameter: 4,879 km",
                    "Mass: 3.3 × 10²³ kg",
                    "Orbit distance: 57.9M km",
                    "Orbit period: 88 days",
                    "Surface temp: -173°C to 427°C",
                    "Moons: None"
                ],
                "additional_info": [
                    "Mercury is the smallest planet in our solar system.",
                    "It's only slightly larger than Earth's Moon.",
                    "A day on Mercury lasts 59 Earth days.",
                    "A year on Mercury is just 88 Earth days."
                ]
            }
        }
    
    def setup_ui(self):
        button_height = 28
        button_width = 100
        
        self.object_buttons = []
        objects = ["Sun", "Mercury"]
        
        for i, obj in enumerate(objects):
            self.object_buttons.append(Button(
                x=self.x + 20,
                y=self.y + self.height - 80 - i * (button_height + 10),
                width=button_width,
                height=button_height,
                text=obj,
                action=lambda o=obj: self.show_additional_info(o)
            ))
        
        self.toggle_button = Button(
            x=self.x + 20,
            y=self.y + self.height - 40,
            width=140,
            height=30,
            text="Toggle Objects ▲",
            action=self.toggle_object_buttons
        )
        
        self.collapse_button = Button(
            x=self.x + self.width - 35,
            y=self.y + self.height - 40,
            width=30,
            height=30,
            text="−",
            action=self.toggle_collapse,
            text_size=22
        )
    
    def draw(self, obj):
        if panel_collapsed:
            self.draw_collapsed_panel()
            return
            
        glDisable(GL_LIGHTING)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, WIDTH, 0, HEIGHT)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        self.draw_cosmic_panel(self.x, self.y, self.width, self.height)
              
        self.toggle_button.draw()
        self.collapse_button.draw()
        
        if object_buttons_visible:
            for button in self.object_buttons:
                button.draw()
        
        if obj and obj in self.object_info:
            text_x = self.x + 25
            text_y = self.y + self.height - 110
            
            for line in self.object_info[obj]["basic_info"]:
                self.render_text(line, text_x, text_y, (0.7, 0.8, 1.0))
                text_y -= 25
        
        if additional_info:
            self.draw_additional_info_window()
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glEnable(GL_LIGHTING)
    
    def draw_collapsed_panel(self):
        glDisable(GL_LIGHTING)
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, WIDTH, 0, HEIGHT)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        collapsed_width = 180
        collapsed_height = 40
        self.draw_cosmic_panel(self.x, self.y, collapsed_width, collapsed_height)
        
        title = "Objects Panel"
        title_width = self.text_width(title)
        self.render_text(title, self.x + (collapsed_width - title_width) // 2, 
                        self.y + collapsed_height - 15, (0.8, 0.9, 1.0))
        
        expand_button = Button(
            x=self.x + collapsed_width - 35,
            y=self.y + collapsed_height - 40,
            width=30,
            height=30,
            text="+",
            action=self.toggle_collapse,
            text_size=22
        )
        expand_button.draw()
        
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glEnable(GL_LIGHTING)
    
    def draw_cosmic_panel(self, x, y, width, height):
        glBegin(GL_QUADS)
        glColor4f(0.05, 0.05, 0.12, 0.9)
        glVertex2f(x, y)
        glColor4f(0.1, 0.1, 0.2, 0.9)
        glVertex2f(x + width, y)
        glColor4f(0.07, 0.07, 0.15, 0.9)
        glVertex2f(x + width, y + height)
        glColor4f(0.03, 0.03, 0.1, 0.9)
        glVertex2f(x, y + height)
        glEnd()
        
        glColor4f(0.3, 0.5, 0.9, 0.7)
        glLineWidth(2.5)
        glBegin(GL_LINE_LOOP)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()
        
        self.draw_star(x + 10, y + 10, 3, 0.8)
        self.draw_star(x + width - 10, y + 10, 3, 0.8)
        self.draw_star(x + 10, y + height - 10, 3, 0.8)
        self.draw_star(x + width - 10, y + height - 10, 3, 0.8)
    
    def draw_star(self, x, y, size, brightness):
        glColor3f(brightness, brightness, brightness)
        glPointSize(size)
        glBegin(GL_POINTS)
        glVertex2f(x, y)
        glEnd()
    
    def draw_additional_info_window(self):
        global info_window_dragging, drag_offset
        
        if additional_info not in self.object_info:
            return
        
        info = self.object_info[additional_info]
        window_width = 500
        window_height = 400
        
        if info_window_pos[0] == 0 and info_window_pos[1] == 0:
            info_window_pos[0] = (WIDTH - window_width) // 2
            info_window_pos[1] = (HEIGHT - window_height) // 2
        
        x, y = info_window_pos[0], info_window_pos[1]
        
        glBegin(GL_QUADS)
        glColor4f(0.05, 0.05, 0.12, 0.95)
        glVertex2f(x, y)
        glColor4f(0.1, 0.1, 0.2, 0.95)
        glVertex2f(x + window_width, y)
        glColor4f(0.07, 0.07, 0.15, 0.95)
        glVertex2f(x + window_width, y + window_height)
        glColor4f(0.03, 0.03, 0.1, 0.95)
        glVertex2f(x, y + window_height)
        glEnd()
        
        glBegin(GL_QUADS)
        glColor4f(0.15, 0.15, 0.3, 0.9)
        glVertex2f(x, y + window_height - 40)
        glColor4f(0.2, 0.2, 0.4, 0.9)
        glVertex2f(x + window_width, y + window_height - 40)
        glColor4f(0.15, 0.15, 0.3, 0.9)
        glVertex2f(x + window_width, y + window_height)
        glColor4f(0.1, 0.1, 0.25, 0.9)
        glVertex2f(x, y + window_height)
        glEnd()
        
        glColor4f(0.3, 0.5, 0.9, 0.7)
        glLineWidth(2.5)
        glBegin(GL_LINE_LOOP)
        glVertex2f(x, y)
        glVertex2f(x + window_width, y)
        glVertex2f(x + window_width, y + window_height)
        glVertex2f(x, y + window_height)
        glEnd()
        
        title_width = self.text_width(info["title"])
        self.render_text(info["title"], x + (window_width - title_width) // 2, 
                        y + window_height - 28, (0.9, 0.95, 1.0))
        
        close_btn = Button(
            x=x + window_width - 40,
            y=y + window_height - 40,
            width=30,
            height=30,
            text="✕",
            action=self.close_additional_info,
            text_size=22
        )
        close_btn.draw()
        
        content_x = x + 30
        content_y = y + window_height - 70
        line_height = 25
        
        for line in info["basic_info"]:
            self.render_text(line, content_x, content_y, (0.7, 0.8, 1.0))
            content_y -= line_height
        
        content_y -= 15
        glColor3f(0.3, 0.5, 0.9)
        glLineWidth(1.0)
        glBegin(GL_LINES)
        glVertex2f(content_x, content_y)
        glVertex2f(content_x + window_width - 60, content_y)
        glEnd()
        content_y -= 20
        
        for line in info["additional_info"]:
            self.render_text(line, content_x, content_y, (0.8, 0.9, 1.0))
            content_y -= line_height
        
        if info_window_dragging and glfw.get_mouse_button(_window, glfw.MOUSE_BUTTON_LEFT) == glfw.PRESS:
            mouse_x, mouse_y = glfw.get_cursor_pos(_window)
            mouse_y = HEIGHT - mouse_y
            info_window_pos[0] = mouse_x - drag_offset[0]
            info_window_pos[1] = mouse_y - drag_offset[1]
        else:
            info_window_dragging = False
    
    def text_width(self, text=None):
        if text is None:
            text = self.text
        width = 0
        for char in text:
            width += glutBitmapWidth(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))
        return width
    
    def render_text(self, text, x, y, color=(1.0, 1.0, 1.0)):
        glColor3f(*color)
        glWindowPos2f(x, y)
        for char in text:
            glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))
    
    def show_additional_info(self, obj_name):
        global additional_info, info_window_pos
        additional_info = obj_name
        info_window_pos = [0, 0]
    
    def close_additional_info(self):
        global additional_info, info_window_dragging
        additional_info = None
        info_window_dragging = False
    
    def toggle_object_buttons(self):
        global object_buttons_visible
        object_buttons_visible = not object_buttons_visible
        self.toggle_button.text = "Toggle Objects ▲" if object_buttons_visible else "Toggle Objects ▼"
    
    def toggle_collapse(self):
        global panel_collapsed
        panel_collapsed = not panel_collapsed
    
    def check_click(self, x, y):
        global info_window_dragging, drag_offset
        
        if panel_collapsed:
            collapsed_width = 180
            collapsed_height = 40
            if (self.x + collapsed_width - 35 <= x <= self.x + collapsed_width - 5 and
                self.y + collapsed_height - 40 <= y <= self.y + collapsed_height - 10):
                self.toggle_collapse()
                return True
            return False
            
        if self.toggle_button.is_clicked(x, y):
            self.toggle_button.trigger()
            return True
        
        if self.collapse_button.is_clicked(x, y):
            self.collapse_button.trigger()
            return True
        
        if object_buttons_visible:
            for button in self.object_buttons:
                if button.is_clicked(x, y):
                    button.trigger()
                    return True
        
        if additional_info:
            info = self.object_info[additional_info]
            window_width = 500
            window_height = 400
            
            win_x, win_y = info_window_pos[0], info_window_pos[1]
            
            if win_x == 0 and win_y == 0:
                win_x = (WIDTH - window_width) // 2
                win_y = (HEIGHT - window_height) // 2
            
            if (win_x + window_width - 40 <= x <= win_x + window_width - 10 and
                win_y + window_height - 40 <= y <= win_y + window_height - 10):
                self.close_additional_info()
                return True
            
            if (win_x <= x <= win_x + window_width and
                win_y + window_height - 40 <= y <= win_y + window_height):
                info_window_dragging = True
                drag_offset = [x - win_x, y - win_y]
                return True
        
        return False

gravity_button = Button(20, HEIGHT - 70, 100, 50, "Gravity", "show_gravity_grid")
orbit_button = Button(140, HEIGHT - 70, 100, 50, "Orbit", "show_orbit_path")
hitbox_button = Button(260, HEIGHT - 70, 100, 50, "HitBox", "show_hitbox")
info_panel = InfoPanel()

class Slider:
    def __init__(self, x, y, width, height, min_val, max_val, initial_val, label, variable_name):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.label = label
        self.dragging = False
        self.variable_name = variable_name
        self.hovered = False
    
    def draw(self):
        glDisable(GL_LIGHTING)
        
        bg_color = (0.25, 0.25, 0.3) if self.hovered else (0.2, 0.2, 0.25)
        glColor3f(*bg_color)
        glBegin(GL_QUADS)
        glVertex2f(self.x, self.y)
        glVertex2f(self.x + self.width, self.y)
        glVertex2f(self.x + self.width, self.y + self.height)
        glVertex2f(self.x, self.y + self.height)
        glEnd()
        
        active_width = ((self.value - self.min_val) / (self.max_val - self.min_val)) * self.width
        fill_color = (0.4, 0.6, 0.9) if self.hovered else (0.3, 0.5, 0.8)
        glColor3f(*fill_color)
        glBegin(GL_QUADS)
        glVertex2f(self.x, self.y)
        glVertex2f(self.x + active_width, self.y)
        glVertex2f(self.x + active_width, self.y + self.height)
        glVertex2f(self.x, self.y + self.height)
        glEnd()
        
        slider_x = self.x + active_width
        handle_color = (0.8, 0.9, 1.0) if self.hovered or self.dragging else (0.6, 0.8, 1.0)
        glColor3f(*handle_color)
        glBegin(GL_QUADS)
        glVertex2f(slider_x - 6, self.y - 6)
        glVertex2f(slider_x + 6, self.y - 6)
        glVertex2f(slider_x + 6, self.y + self.height + 6)
        glVertex2f(slider_x - 6, self.y + self.height + 6)
        glEnd()
        
        border_color = (0.8, 0.8, 0.8) if self.hovered else (0.7, 0.7, 0.7)
        glColor3f(*border_color)
        glLineWidth(1.0)
        glBegin(GL_LINE_LOOP)
        glVertex2f(self.x, self.y)
        glVertex2f(self.x + self.width, self.y)
        glVertex2f(self.x + self.width, self.y + self.height)
        glVertex2f(self.x, self.y + self.height)
        glEnd()
        
        text = f"{self.label}: {self.value:.4f}"
        text_color = (0.9, 0.9, 0.9) if self.hovered else (0.8, 0.8, 0.8)
        self.render_text(text, self.x, self.y + self.height + 5, color=text_color)
        
        glEnable(GL_LIGHTING)
    
    def render_text(self, text, x, y, color=(1.0, 1.0, 1.0)):
        glColor3f(*color)
        glWindowPos2f(x, y)
        for char in text:
            glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))
    
    def check_click(self, x, y):
        if (self.x <= x <= self.x + self.width and 
            self.y - 6 <= y <= self.y + self.height + 6):
            self.dragging = True
            self.update_value(x)
            return True
        return False
    
    def check_hover(self, x, y):
        self.hovered = (self.x <= x <= self.x + self.width and 
                       self.y - 6 <= y <= self.y + self.height + 6)
        return self.hovered
    
    def update_value(self, x):
        if self.dragging:
            x = max(self.x, min(self.x + self.width, x))
            self.value = np.interp(
                x,
                [self.x, self.x + self.width],
                [self.min_val, self.max_val]
            )
            globals()[self.variable_name] = self.value
    
    def end_drag(self):
        self.dragging = False

def set_window(window):
    global _window
    _window = window

def render_text_2d(text, x, y, color=(1.0, 1.0, 1.0)):
    glDisable(GL_LIGHTING)
    glColor3f(*color)
    glWindowPos2f(x, y)
    for char in text:
        glutBitmapCharacter(GLUT_BITMAP_TIMES_ROMAN_24, ord(char))
    glEnable(GL_LIGHTING)

def handle_button_click(x, y):
    ui_y = HEIGHT - y
    
    if info_panel.check_click(x, ui_y):
        return True
    
    if gravity_button.is_clicked(x, ui_y):
        gravity_button.trigger()
        return True
    elif orbit_button.is_clicked(x, ui_y):
        orbit_button.trigger()
        return True
    elif hitbox_button.is_clicked(x, ui_y):
        hitbox_button.trigger()
        return True
    
    return False

def handle_hover(x, y):
    ui_y = HEIGHT - y
    
    gravity_button.check_hover(x, ui_y)
    orbit_button.check_hover(x, ui_y)
    hitbox_button.check_hover(x, ui_y)
    
    for slider in [orbit_slider, planet_rotation_slider, sun_rotation_slider]:
        slider.check_hover(x, ui_y)
    
    info_panel.check_click(x, ui_y)

def handle_slider_click(x, y):
    ui_y = HEIGHT - y
    if orbit_slider.check_click(x, ui_y):
        return True
    if planet_rotation_slider.check_click(x, ui_y):
        return True
    if sun_rotation_slider.check_click(x, ui_y):
        return True
    return False

def check_object_at_position(x, y):
    if x < 0 or x >= WIDTH or y < 0 or y >= HEIGHT:
        return None
    
    viewport = glGetIntegerv(GL_VIEWPORT)
    modelview = glGetDoublev(GL_MODELVIEW_MATRIX)
    projection = glGetDoublev(GL_PROJECTION_MATRIX)
    
    try:
        win_z = glReadPixels(x, y, 1, 1, GL_DEPTH_COMPONENT, GL_FLOAT)[0][0]
    except:
        win_z = 1.0
    
    if win_z == 1.0:
        return None
    
    world_pos = gluUnProject(x, y, win_z, modelview, projection, viewport)
    
    sun_dist = np.linalg.norm(world_pos - np.array([0.0, 0.0, 0.0]))
    mercury_pos = np.array([
        orbit_radius * math.cos(orbit_angle),
        0.0,
        orbit_radius * math.sin(orbit_angle)
    ])
    mercury_dist = np.linalg.norm(world_pos - mercury_pos)
    
    if sun_dist < sun_radius * 1.2:
        return "Sun"
    elif mercury_dist < mercury_radius * 1.2:
        return "Mercury"
    return None

def handle_object_selection(x, y):
    global selected_object
    selected_object = check_object_at_position(x, y)

def end_window_drag():
    global info_window_dragging
    info_window_dragging = False

orbit_slider = Slider(20, 80, 250, 15, 0.0, 0.0360, 0.0008, "Orbit Speed", "orbit_speed")
planet_rotation_slider = Slider(20, 130, 250, 15, 0.0, 20.0000, 0.0041, "Planet Rotation", "planet_rotation_speed")
sun_rotation_slider = Slider(20, 180, 250, 15, 0.0, 20.0000, 0.0004, "Sun Rotation", "sun_rotation_speed")