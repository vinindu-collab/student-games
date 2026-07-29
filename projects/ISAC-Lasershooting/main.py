import pgzrun
import random
from pgzhelper import*
WIDTH=720
HEIGHT=480

enemies=[]
laser=[]
enemylasers=[]
music_types = ["blaster1","blaster2","blaster3","flight1","flight2"]


player=Actor("playership1_blue")
player.pos=(WIDTH/2, HEIGHT-100)
player.hp=100
score=0

def draw():
    if player.hp>0:
        screen.clear()
        player.draw()
        for enemy1 in enemies:
            enemy1.draw()
        for playerlaser in laser:
            playerlaser.draw()
        for enemylaser in enemylasers:
            enemylaser.draw()
        screen.draw.text(("Player Health:" + str(player.hp)+ "."),(10,10),color="white",fontsize=30)

        screen.draw.text(("Score:"+str(score)+"."),(10,30),color="white",fontsize=30)
    else:
        screen.draw.text(("GAME OVER"),(150,230),color="red",fontsize=100)



def update():
    global score
    if keyboard.w:
        player.y -=2
    if keyboard.a:
        player.x -=2
    if keyboard.d:
        player.x +=2
    if keyboard.s:
        player.y +=2
    if player.x>750:
        player.hp-=1
    if player.y>480:
        player.hp-=1
    if player.x<0:
        player.hp-=1
    if player.y<0:
        player.hp-=1

    enemy_types= ["enemyred1","enemyred2","enemyred3", "enemyred4","enemyred5"]
    if random.randint(0,100)<5:
        enemy=Actor(random.choice(enemy_types))
        enemy.x=random.randint(0,WIDTH)
        enemies.append(enemy)
        if player:
            enemy.point_towards(player)
    for enemy in enemies[:]:
        enemy.move_forward(2)

    if keyboard.space:
        if random.randint(0,100)<10:
            sounds.playerblaster.play()
            playerlaser= Actor("laserblue05")
            playerlaser.x=player.x
            playerlaser.y=player.y-40
            if enemies:
                playerlaser.point_towards(random.choice(enemies))
            else:
                playerlaser.angle=90
            laser.append(playerlaser)

    for playerlaser in laser[:]:
        playerlaser.move_forward(5)
        if playerlaser.bottom<0:
            laser.remove(playerlaser)
        else:
            for enemy in enemies[:]:
                if playerlaser.colliderect(enemy):
                        score+=5
                        enemies.remove(enemy)
                break

    for enemy in enemies:
        if random.randint(0,100)<5:
            enemylaser=Actor("laserred05")
            enemylaser.x=enemy.x
            enemylaser.y=enemy.y+40
            if player:
                enemylaser.point_towards(player)
            enemylasers.append(enemylaser)
        if enemy.collide_pixel(player):
            player.hp-=10
            enemies.remove(enemy)

    for enemylaser in enemylasers[:]:
        enemylaser.move_forward(4)
        if enemylaser.bottom>HEIGHT:
            enemylasers.remove(enemylaser)
        else:
            if enemylaser.collide_pixel(player):
                enemylasers.remove(enemylaser)
                player.hp-=5
                break




    for mus in music_types:
        if random.randint(0,10000)<10:
            music.play(mus)




pgzrun.go()
