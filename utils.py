import glfw
from OpenGL.GL import *
from PIL import Image
from OpenGL.GLU import *
from settings import orbit_speed, planet_rotation_speed, sun_rotation_speed

def load_texture(image_path):
    try:
        image = Image.open(image_path)
        image = image.transpose(Image.FLIP_TOP_BOTTOM)
        image_data = image.convert("RGBA").tobytes()
        
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, image.width, image.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, image_data)
        
        return texture_id
    except Exception as e:
        print(f"Error loading texture: {image_path}")
        print(f"Error details: {e}")
        return None

def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    glLightfv(GL_LIGHT0, GL_POSITION, [0.0, 0.0, 0.0, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 0.9, 0.7, 1.0])
    glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 0.9, 0.7, 1.0])
    glLightfv(GL_LIGHT0, GL_AMBIENT, [0.1, 0.1, 0.1, 1.0])
    
    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, 1.0)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, 0.05)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, 0.001)
    
    glEnable(GL_COLOR_MATERIAL)
    glEnable(GL_NORMALIZE)

def scroll_callback(window, xoffset, yoffset):
    global orbit_speed, planet_rotation_speed, sun_rotation_speed
    
    if glfw.get_key(window, glfw.KEY_LEFT_CONTROL) == glfw.PRESS:
        sun_rotation_speed += yoffset * 0.0001
        sun_rotation_speed = max(0.0, min(20.0005, sun_rotation_speed))
    elif glfw.get_key(window, glfw.KEY_LEFT_SHIFT) == glfw.PRESS:
        planet_rotation_speed += yoffset * 0.01
        planet_rotation_speed = max(0.0, min(20.0000, planet_rotation_speed))
    else:
        orbit_speed += yoffset * 0.0001
        orbit_speed = max(0.0001, min(0.0360, orbit_speed))