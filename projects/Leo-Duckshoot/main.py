import pgzrun
WIDTH=720
HEIGHT=480
import pygame
import random
score=0

pygame.mouse.set_visible(False)

target1 = Actor("target_red1")
target2 = Actor("target_red2")
target4 = Actor("target_white")
target5 = Actor("duck_brown")
target6 = Actor("duck_yellow")
crosshair = Actor("crosshair_red_large")

target1.x=WIDTH/2
target1.y=HEIGHT/2
target2.right=WIDTH
target2.bottom=HEIGHT
target4.x=600
target4.y=100
target5.x=100
target5.y=120
target6.x=700
target6.y=300


def update():
    target1.x +=1
    if target1.right>800:
        target1.right=0
        target1.bottom=HEIGHT/2
        target1.bottom=random.randint(0,HEIGHT-target1.height)
    target2.x -=5
    if target2.left<0:
        target2.right=720
        target2.bottom=HEIGHT
        target2.bottom=random.randint(0,HEIGHT-target2.height)
    target4.x +=3
    if target4.left>WIDTH:
        target4.right=0
        target4.top=random.randint(0,HEIGHT-target4.height)
    target5.x +=4
    if target5.right>800:
        target5.right=0
        target5.top=random.randint(0,HEIGHT-target5.height)
    target6.x += 2
    if target6.right>800:
        target6.right=0
        target6.bottom=random.randint(0,HEIGHT-target6.height)



def draw():
    screen.clear()
    target1.draw()
    target2.draw()
    target4.draw()
    target5.draw()
    target6.draw()
    crosshair.draw()
    screen.draw.text(str(score),(10,10),color="white",fontsize=30)

def on_mouse_move(pos):
    print(pos)
    crosshair.pos = pos

def on_mouse_down():
    global score
    print("Mouse clicked")
    sounds.gun_shot.play()
    if crosshair.colliderect(target5):
       score -= 50
       target5.right = 0
       target5.top=random.randint(0,HEIGHT-target1.height)
    if crosshair.colliderect(target6):
        target6.right = 0
        target6.bottom=random.randint(0,HEIGHT-target2.height)
        score -=50
    if crosshair.colliderect(target4):
        target4.right=0
        target4.top=random.randint(0,HEIGHT-target4.height)
        score +=10
    if crosshair.colliderect(target2):
        target2.right=720
        target2.bottom=random.randint(0,HEIGHT-target5.height)
        score +=10
    if crosshair.colliderect(target1):
        target1.right=0
        target1.bottom=random.randint(0,HEIGHT-target6.height)
        score +=10






pgzrun.go()
