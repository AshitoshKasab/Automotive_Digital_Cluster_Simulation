#Author: Er_Ashitosh_Kasab
#Date: 08-05-2026
import pygame, sys, math, time

pygame.init()
pygame.mixer.init()

W, H = 1280, 520
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("BMW Cluster - Manual Control")

clock = pygame.time.Clock()

# Colors
BLACK=(0,0,0); WHITE=(255,255,255)
BLUE=(0,120,255); RED=(255,60,60)
GREEN=(0,255,140); GRAY=(120,120,120)

font_s = pygame.font.SysFont("Arial", 18)
font_m = pygame.font.SysFont("Arial", 28)
font_l = pygame.font.SysFont("Arial", 90, bold=True)

CX, CY = W//2, H//2
L_G = (CX-340, CY)
R_G = (CX+340, CY)

# ---------------- STATE ----------------
speed = 0
rpm = 800
gear = "D"

throttle = 0
brake = 0

indicator_left = False
indicator_right = False
blink_state = False
last_blink = 0

# ---------------- SOUND ----------------
try:
    engine_sound = pygame.mixer.Sound(
        r"Cluster\Sounds\m4-audio-file-in-wav-format.wav"
    )
    engine_channel = engine_sound.play(-1)
except:
    engine_channel = None

def update_engine_sound(rpm):
    if engine_channel:
        volume = min(1.0, rpm / 6000)
        engine_channel.set_volume(volume)

# ---------------- DRAW ----------------
def draw_ticks(center, r, max_v, step):
    for i in range(0, max_v+1, step):
        ang = (i/max_v)*270 - 135

        x1 = center[0] + r*math.cos(math.radians(ang))
        y1 = center[1] + r*math.sin(math.radians(ang))
        x2 = center[0] + (r-16)*math.cos(math.radians(ang))
        y2 = center[1] + (r-16)*math.sin(math.radians(ang))

        pygame.draw.line(screen, WHITE, (x1,y1), (x2,y2), 2)

        if i % (step*2) == 0:
            tx = center[0] + (r-40)*math.cos(math.radians(ang))
            ty = center[1] + (r-40)*math.sin(math.radians(ang))
            txt = font_s.render(str(i), True, WHITE)
            screen.blit(txt, txt.get_rect(center=(tx,ty)))

def draw_needle(center, r, value, max_v, color):
    ang = (value/max_v)*270 - 135
    nx = center[0] + (r-28)*math.cos(math.radians(ang))
    ny = center[1] + (r-28)*math.sin(math.radians(ang))
    pygame.draw.line(screen, color, center, (nx,ny), 4)

def draw_center():
    sp = font_l.render(str(int(speed)), True, WHITE)
    screen.blit(sp, sp.get_rect(center=(CX, CY-30)))

    g = font_m.render(gear, True, WHITE)
    screen.blit(g, g.get_rect(center=(CX, CY+50)))

    t = time.strftime("%H:%M")
    screen.blit(font_s.render(t, True, WHITE), (20, H-30))

def indicators():
    global blink_state

    if pygame.time.get_ticks() - last_blink > 500:
        blink_state = not blink_state

    if indicator_left and blink_state:
        pygame.draw.polygon(screen, GREEN, [(CX-70,60),(CX-95,72),(CX-70,84)])

    if indicator_right and blink_state:
        pygame.draw.polygon(screen, GREEN, [(CX+70,60),(CX+95,72),(CX+70,84)])

# ---------------- MAIN LOOP ----------------
while True:
    screen.fill(BLACK)

    keys = pygame.key.get_pressed()

    # -------- THROTTLE CONTROL --------
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        throttle += 0.02
    else:
        throttle -= 0.01

    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        brake += 0.03
    else:
        brake -= 0.02

    if keys[pygame.K_SPACE]:
        brake = 1

    throttle = max(0, min(1, throttle))
    brake = max(0, min(1, brake))

    # -------- VEHICLE PHYSICS --------
    acceleration = throttle * 2.5
    deceleration = brake * 4.0

    speed += acceleration
    speed -= deceleration

    # natural drag
    speed -= 0.05

    speed = max(0, min(240, speed))

    # RPM mapping
    rpm = 800 + (speed/240)*6000

    update_engine_sound(rpm)

    # -------- INDICATOR CONTROL --------
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()

        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_a:
                indicator_left = not indicator_left
            if e.key == pygame.K_d:
                indicator_right = not indicator_right

    # -------- DRAW --------
    draw_ticks(L_G,180,240,20)
    draw_ticks(R_G,180,8000,1000)

    draw_needle(L_G,180,speed,240,BLUE)
    draw_needle(R_G,180,rpm,8000,RED)

    draw_center()
    indicators()

    pygame.display.update()
    clock.tick(60)