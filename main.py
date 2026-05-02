import pygame
import random
import math

pygame.init()
pygame.mixer.init()

# ---------- MUSIC ----------
pygame.mixer.music.load("videoplayback-_1_.mp3")
pygame.mixer.music.set_volume(1.0)
pygame.mixer.music.play(-1)

# ---------- SOUND ----------
beep = pygame.mixer.Sound("beep.mp3")
beep.set_volume(0.4)

WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 26)
big_font = pygame.font.SysFont("arial", 40)

# ---------- IMAGES ----------
boss_img = pygame.transform.scale(pygame.image.load("images.jpeg"), (200,150))
title_img = pygame.transform.scale(pygame.image.load("title.png"), (700,200))

arena = pygame.Rect(200,150,500,300)

px, py = 450, 300
speed = 5
player_hp = 100

boss_hp = 1000
boss_x = WIDTH//2 - 100
boss_y = 20
hit_timer = 0

boss_lines = [
    "you can't win.",
    "too slow.",
    "give up.",
    "bad time."
]

current_line = ""
displayed_text = ""
text_index = 0
text_timer = 0

state = "start"
difficulty = 0

settings = [
    {"rate":40, "heals":7},
    {"rate":25, "heals":5},
    {"rate":15, "heals":5},
]

phase = "fight"
phase_timer = 0
menu_selected = 0
heals = 5

bullets = []
bones = []

# ---------- ATTACKS ----------
def shoot_player():
    dx = px-(boss_x+100)
    dy = py-(boss_y+75)
    d = max(1,(dx*dx+dy*dy)**0.5)
    return [boss_x+100,boss_y+75,dx/d*6,dy/d*6]

def fan_attack():
    shots=[]
    for angle in range(-40, 41, 10):
        rad = math.radians(angle)
        shots.append([boss_x+100, boss_y+75, math.sin(rad)*5, math.cos(rad)*5])
    return shots

def rain_attack():
    return [[random.randint(arena.left, arena.right), arena.top, 0, random.randint(4,8)] for _ in range(8)]

def bone_attack():
    if random.choice([0,1]):
        return [arena.left, random.randint(arena.top, arena.bottom), 6, 0]
    else:
        return [arena.right, random.randint(arena.top, arena.bottom), -6, 0]

# ---------- HIT ----------
def check_hit():
    global player_hp
    for b in bullets[:]:
        if abs(b[0]-px)<10 and abs(b[1]-py)<10:
            player_hp -= 15
            bullets.remove(b)

    for b in bones[:]:
        if abs(b[0]-px)<12 and abs(b[1]-py)<12:
            player_hp -= 10
            bones.remove(b)

# ---------- LOOP ----------
running=True
while running:
    screen.fill((0,0,0))

    for e in pygame.event.get():
        if e.type==pygame.QUIT:
            running=False

        if e.type==pygame.KEYDOWN:

            if state == "start":
                if e.key == pygame.K_RETURN:
                    state = "menu"

            elif state == "menu":
                if e.key == pygame.K_UP:
                    difficulty = (difficulty - 1) % 3
                if e.key == pygame.K_DOWN:
                    difficulty = (difficulty + 1) % 3
                if e.key == pygame.K_RETURN:
                    heals = settings[difficulty]["heals"]
                    state = "game"

            elif state == "game" and phase=="pause":
                if e.key==pygame.K_UP: menu_selected=0
                if e.key==pygame.K_DOWN: menu_selected=1

                if e.key==pygame.K_RETURN:
                    if menu_selected==0 and heals>0:
                        player_hp=min(100,player_hp+30)
                        heals-=1
                    else:
                        boss_hp-=50
                        hit_timer=10
                    phase="fight"

    # ---------- START ----------
    if state == "start":
        screen.blit(title_img, (100,120))
        screen.blit(font.render("PRESS ENTER",True,(255,255,255)),(350,400))
        pygame.display.flip()
        continue

    # ---------- MENU ----------
    if state == "menu":
        for i,t in enumerate(["EASY","MEDIUM","HARD"]):
            c=(255,255,0) if i==difficulty else (255,255,255)
            screen.blit(big_font.render(t,True,c),(370,250+i*60))
        pygame.display.flip()
        continue

    # ---------- MOVEMENT ----------
    keys=pygame.key.get_pressed()
    if phase=="fight":
        if keys[pygame.K_LEFT]: px-=speed
        if keys[pygame.K_RIGHT]: px+=speed
        if keys[pygame.K_UP]: py-=speed
        if keys[pygame.K_DOWN]: py+=speed

    px=max(arena.left,min(arena.right,px))
    py=max(arena.top,min(arena.bottom,py))

    phase_timer+=1
    rate = settings[difficulty]["rate"]

    # ---------- ATTACK LOGIC ----------
    if phase=="fight":
        if phase_timer % rate == 0:
            bullets.append(shoot_player())

        if phase_timer % (rate*2) == 0:
            bullets.extend(fan_attack())

        if phase_timer % (rate*3) == 0:
            bullets.extend(rain_attack())

        if phase_timer % 50 == 0:
            bones.append(bone_attack())

        # движение
        for b in bullets:
            b[0]+=b[2]; b[1]+=b[3]
        for b in bones:
            b[0]+=b[2]; b[1]+=b[3]

        check_hit()

        if phase_timer > 250:
            phase="pause"
            phase_timer=0
            current_line=random.choice(boss_lines)
            displayed_text=""
            text_index=0
            text_timer=0

    # ---------- TEXT ----------
    if phase=="pause" and text_index<len(current_line):
        text_timer+=1
        if text_timer>2:
            displayed_text+=current_line[text_index]
            text_index+=1
            text_timer=0
            if text_index % 2 == 0:
                beep.play()

    # ---------- BOSS ----------
    if hit_timer>0:
        hit_timer-=1
        img=boss_img.copy()
        img.fill((255,0,0), special_flags=pygame.BLEND_RGB_ADD)
        screen.blit(img,(boss_x+random.randint(-5,5),boss_y+random.randint(-5,5)))
    else:
        screen.blit(boss_img,(boss_x,boss_y))

    # ---------- DRAW ----------
    pygame.draw.rect(screen,(255,255,255),arena,2)
    pygame.draw.circle(screen,(255,0,0),(px+5,py+5),5)

    for b in bullets:
        pygame.draw.circle(screen,(255,255,255),(int(b[0]),int(b[1])),5)

    for b in bones:
        pygame.draw.rect(screen,(255,255,255),(b[0],b[1],20,6))

    # ---------- SPEECH ----------
    if phase=="pause":
        bx=boss_x+220; by=boss_y+20
        pygame.draw.rect(screen,(255,255,255),(bx,by,260,80),border_radius=10)
        pygame.draw.polygon(screen,(255,255,255),[(bx,by+40),(bx-20,by+30),(bx,by+20)])
        screen.blit(font.render(displayed_text,True,(0,0,0)),(bx+10,by+25))

        c1=(255,255,0) if menu_selected==0 else (255,255,255)
        c2=(255,255,0) if menu_selected==1 else (255,255,255)

        screen.blit(font.render(f"Heal [{heals}]",True,c1),(350,300))
        screen.blit(font.render("Attack",True,c2),(350,340))

    # ---------- UI ----------
    pygame.draw.rect(screen,(0,0,0),(10,10,300,40))
    screen.blit(font.render(f"HP: {player_hp} | BOSS: {boss_hp}",True,(255,255,255)),(20,20))

    # ---------- END ----------
    if player_hp<=0:
        screen.blit(big_font.render("YOU DIED",True,(255,0,0)),(320,280))
        pygame.display.flip(); pygame.time.delay(2000); break

    if boss_hp<=0:
        screen.blit(big_font.render("BOSS DEFEATED!",True,(0,255,0)),(260,280))
        pygame.display.flip(); pygame.time.delay(3000); break

    pygame.display.flip()
    clock.tick(60)

pygame.quit()