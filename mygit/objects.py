import numpy as np
import math
import random
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
from settings import *
from utils import load_texture

stars = [(random.uniform(-500, 500), 
         random.uniform(-500, 500), 
         random.uniform(-500, 500), 
         (1.0, 1.0, 1.0)) for _ in range(1500)]

orbit_points = [(orbit_radius * math.cos(angle), 0, orbit_radius * math.sin(angle)) 
               for angle in np.linspace(0, 2 * math.pi, 1000)]

def draw_sphere(radius, slices=32, stacks=32, texture_id=None, is_sun=False, is_planet=False):
    if is_sun:
        glMaterialfv(GL_FRONT, GL_EMISSION, [1.0, 0.8, 0.0, 1.0])
        glMaterialfv(GL_FRONT, GL_DIFFUSE, [1.0, 0.8, 0.0, 1.0])
    elif is_planet:
        glMaterialfv(GL_FRONT, GL_DIFFUSE, [0.7, 0.7, 0.7, 1.0])
    
    if texture_id:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture_id)
    
    quad = gluNewQuadric()
    gluQuadricTexture(quad, GL_TRUE)
    gluSphere(quad, radius, slices, stacks)
    gluDeleteQuadric(quad)
    
    if texture_id:
        glDisable(GL_TEXTURE_2D)

def draw_hitbox(radius, planet_id=None):
    glDisable(GL_LIGHTING)
    
    glColor3f(1.0, 0.0, 0.0)
    glLineWidth(2.0)
    glBegin(GL_LINES)
    glVertex3f(0, radius, 0)
    glVertex3f(0, -radius, 0)
    glEnd()
    
    glColor3f(0.0, 1.0, 0.0)
    glBegin(GL_LINE_LOOP)
    for i in range(64):
        angle = 2 * math.pi * i / 64
        glVertex3f(radius * math.cos(angle), 0, radius * math.sin(angle))
    glEnd()
    
    glColor3f(1.0, 1.0, 0.0)
    for i in range(0, 360, 45):
        angle = math.radians(i)
        glBegin(GL_LINE_STRIP)
        for j in range(-10, 11):
            theta = math.pi * j / 10
            x = radius * math.sin(theta) * math.cos(angle)
            y = radius * math.cos(theta)
            z = radius * math.sin(theta) * math.sin(angle)
            glVertex3f(x, y, z)
        glEnd()
    
    glColor3f(0.0, 0.0, 1.0)
    size = radius * 1.1
    glBegin(GL_LINES)
    glVertex3f(-size, -size, -size); glVertex3f(size, -size, -size)
    glVertex3f(size, -size, -size); glVertex3f(size, -size, size)
    glVertex3f(size, -size, size); glVertex3f(-size, -size, size)
    glVertex3f(-size, -size, size); glVertex3f(-size, -size, -size)
    glVertex3f(-size, size, -size); glVertex3f(size, size, -size)
    glVertex3f(size, size, -size); glVertex3f(size, size, size)
    glVertex3f(size, size, size); glVertex3f(-size, size, size)
    glVertex3f(-size, size, size); glVertex3f(-size, size, -size)
    glVertex3f(-size, -size, -size); glVertex3f(-size, size, -size)
    glVertex3f(size, -size, -size); glVertex3f(size, size, -size)
    glVertex3f(size, -size, size); glVertex3f(size, size, size)
    glVertex3f(-size, -size, size); glVertex3f(-size, size, size)
    glVertex3f(-size, -size, -size); glVertex3f(size, size, size)
    glVertex3f(size, -size, -size); glVertex3f(-size, size, size)
    glVertex3f(-size, -size, size); glVertex3f(size, size, -size)
    glVertex3f(size, -size, size); glVertex3f(-size, size, -size)
    glEnd()
    
    if planet_id is not None:
        glColor3f(1.0, 1.0, 1.0)
        glRasterPos3f(0, radius * 1.2, 0)
        for char in str(planet_id):
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))
    
    glEnable(GL_LIGHTING)

def draw_stars():
    glDisable(GL_LIGHTING)
    glPointSize(1.0)
    glBegin(GL_POINTS)
    for star in stars:
        glColor3f(*star[3])
        glVertex3f(*star[:3])
    glEnd()
    glEnable(GL_LIGHTING)

def draw_gravity_grid():
    glDisable(GL_LIGHTING)
    glColor3f(0.5, 0.5, 0.5)
    glBegin(GL_LINES)
    
    for i in range(-50, 51):
        for j in range(-50, 51):
            x = i * 0.5
            z = j * 0.5
            distance = math.sqrt(x * x + z * z)
            y = -2.0 / (distance + 0.1)
            glVertex3f(x, y, z)
            glVertex3f(x + 0.5, -2.0 / (math.sqrt((x + 0.5) ** 2 + z ** 2) + 0.1), z)
            glVertex3f(x, y, z)
            glVertex3f(x, -2.0 / (math.sqrt(x ** 2 + (z + 0.5) ** 2) + 0.1), z + 0.5)
    glEnd()
    glEnable(GL_LIGHTING)

def draw_orbit_path():
    glDisable(GL_LIGHTING)
    glColor3f(0.5, 0.0, 0.0)
    glBegin(GL_LINE_LOOP)
    for point in orbit_points:
        glVertex3f(*point)
    glEnd()
    glEnable(GL_LIGHTING)