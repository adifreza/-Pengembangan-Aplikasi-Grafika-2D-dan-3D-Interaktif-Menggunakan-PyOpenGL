import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math

# Variabel global untuk kontrol
rotasi_x = 0
rotasi_y = 0
posisi_kamera = [0, 0, 5]
target_kamera = [0, 0, 0]
up_vector = [0, 1, 0]
fov = 45
near_plane = 0.1
far_plane = 100.0

# Material properties untuk shading
ambient = [0.2, 0.2, 0.2, 1.0]
diffuse = [0.8, 0.8, 0.8, 1.0]
specular = [1.0, 1.0, 1.0, 1.0]
shininess = 50.0

# Light properties
light_position = [5.0, -5.0, 5.0, 1.0]
light_ambient = [0.2, 0.2, 0.2, 1.0]
light_diffuse = [1.0, 1.0, 1.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]

def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_DEPTH_TEST)
    
    # Set light properties
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)

def setup_material():
    glMaterialfv(GL_FRONT, GL_AMBIENT, ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, specular)
    glMaterialf(GL_FRONT, GL_SHININESS, shininess)

def gambar_kubus():
    vertices = [
        # Front face
        [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1],
        # Back face
        [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
        # Top face
        [-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1],
        # Bottom face
        [-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1],
        # Right face
        [1, -1, -1], [1, 1, -1], [1, 1, 1], [1, -1, 1],
        # Left face
        [-1, -1, -1], [-1, 1, -1], [-1, 1, 1], [-1, -1, 1]
    ]
    
    normals = [
        # Front face
        [0, 0, 1], [0, 0, 1], [0, 0, 1], [0, 0, 1],
        # Back face
        [0, 0, -1], [0, 0, -1], [0, 0, -1], [0, 0, -1],
        # Top face
        [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0],
        # Bottom face
        [0, -1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0],
        # Right face
        [1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0],
        # Left face
        [-1, 0, 0], [-1, 0, 0], [-1, 0, 0], [-1, 0, 0]
    ]
    
    glBegin(GL_QUADS)
    for i in range(0, len(vertices), 4):
        for j in range(4):
            glNormal3fv(normals[i + j])
            glVertex3fv(vertices[i + j])
    glEnd()

def gambar_piramida():
    vertices = [
        # Base
        [-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1],
        # Front face
        [-1, -1, -1], [1, -1, -1], [0, 1, 0],
        # Right face
        [1, -1, -1], [1, -1, 1], [0, 1, 0],
        # Back face
        [1, -1, 1], [-1, -1, 1], [0, 1, 0],
        # Left face
        [-1, -1, 1], [-1, -1, -1], [0, 1, 0]
    ]
    
    normals = [
        # Base
        [0, -1, 0], [0, -1, 0], [0, -1, 0], [0, -1, 0],
        # Front face
        [0, 0.5, -0.5], [0, 0.5, -0.5], [0, 0.5, -0.5],
        # Right face
        [0.5, 0.5, 0], [0.5, 0.5, 0], [0.5, 0.5, 0],
        # Back face
        [0, 0.5, 0.5], [0, 0.5, 0.5], [0, 0.5, 0.5],
        # Left face
        [-0.5, 0.5, 0], [-0.5, 0.5, 0], [-0.5, 0.5, 0]
    ]
    
    glBegin(GL_QUADS)
    # Base
    for i in range(4):
        glNormal3fv(normals[i])
        glVertex3fv(vertices[i])
    glEnd()
    
    glBegin(GL_TRIANGLES)
    # Side faces
    for i in range(4, len(vertices), 3):
        for j in range(3):
            glNormal3fv(normals[i + j])
            glVertex3fv(vertices[i + j])
    glEnd()

def setup_projection():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fov, 800/600, near_plane, far_plane)
    glMatrixMode(GL_MODELVIEW)

def setup_camera():
    glLoadIdentity()
    gluLookAt(posisi_kamera[0], posisi_kamera[1], posisi_kamera[2],
              target_kamera[0], target_kamera[1], target_kamera[2],
              up_vector[0], up_vector[1], up_vector[2])

def handle_keyboard():
    global rotasi_x, rotasi_y, posisi_kamera, target_kamera, fov
    
    keys = pygame.key.get_pressed()
    
    # Rotasi objek
    if keys[K_LEFT]:
        rotasi_y -= 2
    if keys[K_RIGHT]:
        rotasi_y += 2
    if keys[K_UP]:
        rotasi_x -= 2
    if keys[K_DOWN]:
        rotasi_x += 2
    
    # Kontrol kamera
    if keys[K_w]:
        posisi_kamera[2] -= 0.1
    if keys[K_s]:
        posisi_kamera[2] += 0.1
    if keys[K_a]:
        posisi_kamera[0] -= 0.1
    if keys[K_d]:
        posisi_kamera[0] += 0.1
    if keys[K_q]:
        posisi_kamera[1] += 0.1
    if keys[K_e]:
        posisi_kamera[1] -= 0.1
    
    # Kontrol FOV
    if keys[K_PLUS] or keys[K_EQUALS]:
        fov = min(120, fov + 1)
        setup_projection()
    if keys[K_MINUS]:
        fov = max(10, fov - 1)
        setup_projection()

def main():
    global rotasi_x, rotasi_y
    
    pygame.init()
    screen = pygame.display.set_mode((800, 600), DOUBLEBUF | OPENGL)
    pygame.display.set_caption('Modul B - Grafika 3D Interaktif')
    
    # Setup OpenGL
    setup_projection()
    setup_lighting()
    setup_material()
    
    objek_mode = 'kubus'  # 'kubus' atau 'piramida'
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_1:
                    objek_mode = 'kubus'
                elif event.key == K_2:
                    objek_mode = 'piramida'
                elif event.key == K_SPACE:
                    rotasi_x = 0
                    rotasi_y = 0
                    posisi_kamera = [0, 0, 5]
                    target_kamera = [0, 0, 0]
                    fov = 45
                    setup_projection()
        
        # Handle keyboard input
        handle_keyboard()
        
        # Clear buffers
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        # Setup camera
        setup_camera()
        
        # Apply transformations
        glPushMatrix()
        glRotatef(rotasi_x, 1, 0, 0)
        glRotatef(rotasi_y, 0, 1, 0)
        
        # Draw object
        if objek_mode == 'kubus':
            gambar_kubus()
        else:
            gambar_piramida()
        
        glPopMatrix()
        
        pygame.display.flip()
        pygame.time.wait(10)
    
    pygame.quit()

if __name__ == '__main__':
    main() 