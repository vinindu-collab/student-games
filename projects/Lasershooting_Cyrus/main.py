import pgzrun
import random
from pgzhelper import*
WIDTH = 1024
HEIGHT = 768

enemies = []
enemieslasers = []
playerlasers = []

score = 0


player = Actor("playership1_red")
player.pos = (WIDTH/2, HEIGHT/2)

player.hp = 20

def update():
    global score
    if keyboard.up:
        player.y -= 10
    if keyboard.down:
        player.y += 10
    if keyboard.right:
        player.x += 10
    if keyboard.left:
        player.x -= 10

    if player.right > WIDTH:
        player.x = (WIDTH-player.width/2)
    if player.left < 1:
        player.x = (0+player.width/2)
    if player.bottom > HEIGHT:
        player.y = (HEIGHT-player.height/2)
    if player.top < 1:
        player.y = (0+player.height/2)

    enemy_types = ["enemyblack3","enemyblue3","enemygreen3","enemyred3"]
    if random.randint(0,100)<5:
        enemy1 = Actor(random.choice(enemy_types))
        enemy1.x = random.randint(0,WIDTH)
        enemy1.y = random.randint(0,200)
        enemies.append(enemy1)

    for enemy in enemies:
        enemy.point_towards(player)
        enemy.move_forward(5)
        if random.randint(0,100) < 1:
            laser = Actor("laserred01")
            laser.pos = enemy.pos
            enemieslasers.append(laser)

        if enemy.collide_pixel(player):
            player.hp -= 1
            enemies.remove(enemy)



    for laser in enemieslasers:
        laser.point_towards(player)
        laser.move_forward(10)
        if laser.top > HEIGHT:
            enemieslasers.remove(laser)

        elif laser.collide_pixel(player):
            enemieslasers.remove(laser)
            player.hp -= 1
    if keyboard.space:
        sounds.b.play()
        laser = Actor("lasergreen10")
        laser.pos = player.pos
        playerlasers.append(laser)
        if enemies:
            laser.point_towards(random.choice(enemies))

        playerlasers.append(laser)


    for laser in playerlasers:
        laser.move_forward(5)

    for laser in playerlasers[:]:
        for enemy1 in enemies[:]:
            if laser.colliderect(enemy1):
                enemies.remove(enemy1)
                score += 1

            for laser2 in enemieslasers[:] :
                if laser2.colliderect(laser):
                    enemieslasers.remove(laser2)







def draw():

    if player.hp >= 1:
        screen.clear()
        player.draw()

        screen.draw.text(f"Score: {score}", (10, 20), color="red", fontsize=30)
        screen.draw.text(f"Lifes: {player.hp}", (10, 50), color="red", fontsize=30)

        for enemy in enemies:
            enemy.draw()

        for laser in enemieslasers:
            laser.draw()

        for laser in playerlasers:
            laser.draw()

    else:
        screen.draw.text("GAME OVER",(WIDTH/2,HEIGHT/2), color='white',fontsize = 50)



music.play('a')
pgzrun.go()
