
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time
import random


WINDOW_W, WINDOW_H = 960, 620

ARENA_HX = 280
ARENA_HY = 400
WALL_H   = 40

GOAL_HW    = 70
GOAL_DEPTH = 40
GOAL_H     = 50

BALL_R       = 12
BALL_GRAVITY = 500.0
BALL_FRICTION = 0.997
BALL_BOUNCE  = 0.7
BALL_MAX_SPD = 600.0

CAR_LEN    = 28
CAR_WID    = 16
CAR_HGT    = 9
CAR_BRAKE  = 180.0
CAR_FRICTION = 0.985  
CAR_COL_R  = 22.0
HIT_POWER  = 1.8

AI_MAX_SPD   = 210.0
AI_ACCEL     = 220.0
AI_TURN      = 140.0
AI_DEFEND_Y  = 300.0
AI_CHASE_R   = 350.0
AI_ATTACK_R  = 150.0
CAR_CAR_COL  = 40.0

BOOST_MAX      = 100.0
BOOST_DRAIN    = 40.0
BOOST_REGEN    = 8.0
BOOST_SPD_MULT = 1.7
BOOST_HIT_MULT = 2.0

JUMP_VZ        = 200.0
JUMP_GRAVITY   = 500.0

RAM_IMPULSE    = 350.0
RAM_COST       = 30.0
RAM_COOLDOWN   = 1.0
RAM_KNOCKBACK  = 2.5

HP_MAX         = 100.0
DMG_COLLISION  = 8.0
DMG_RAM        = 20.0
DMG_WALL       = 3.0
DMG_SPEED_THR  = 150.0
HP_REGEN       = 2.0
RESPAWN_TIME   = 2.0

TRAIL_MAX_PTS  = 50
TRAIL_LIFETIME = 1.5

RADAR_SIZE   = 120
RADAR_PAD    = 20
RADAR_X      = WINDOW_W - RADAR_SIZE - RADAR_PAD
RADAR_Y      = WINDOW_H - RADAR_SIZE - RADAR_PAD - 40
RADAR_SCALE  = 0.14

CAM_DIST   = 110.0
CAM_HEIGHT = 55.0
CAM_SMOOTH = 5.0

MATCH_TIME     = 90.0
COUNTDOWN_SECS = 3.0

KEY_TIMEOUT = 0.40


CAR_TYPES = {
    0: {"name": "BALANCED",  "max_spd": 250, "accel": 260, "turn": 160,
        "hit": 1.8, "hp": 100, "col": (0.20, 0.40, 0.90)},
    1: {"name": "SPEEDSTER", "max_spd": 320, "accel": 320, "turn": 190,
        "hit": 1.3, "hp":  70, "col": (0.10, 0.80, 0.95)},
    2: {"name": "TANK",      "max_spd": 190, "accel": 210, "turn": 120,
        "hit": 2.5, "hp": 150, "col": (0.15, 0.25, 0.70)},
}

ARENA_NAMES = {0: "CLASSIC STADIUM", 1: "INDUSTRIAL ARENA", 2: "NEON ARENA"}
ARENA_STYLES = {
    0: {"floor1": (0.18, 0.52, 0.18), "floor2": (0.15, 0.46, 0.15),
        "wall": (0.40, 0.40, 0.48), "sky": (0.06, 0.06, 0.14),
        "mark": (1.0, 1.0, 1.0),
        "wblue": (0.30, 0.30, 0.65), "wred": (0.65, 0.30, 0.30)},
    1: {"floor1": (0.30, 0.28, 0.25), "floor2": (0.25, 0.23, 0.20),
        "wall": (0.55, 0.42, 0.30), "sky": (0.12, 0.08, 0.05),
        "mark": (0.90, 0.75, 0.40),
        "wblue": (0.35, 0.35, 0.55), "wred": (0.55, 0.35, 0.30)},
    2: {"floor1": (0.08, 0.08, 0.18), "floor2": (0.05, 0.05, 0.14),
        "wall": (0.15, 0.15, 0.35), "sky": (0.02, 0.02, 0.08),
        "mark": (0.20, 0.90, 1.00),
        "wblue": (0.10, 0.10, 0.50), "wred": (0.50, 0.10, 0.20)},
}

MODE_ATTACK     = 0
MODE_GOALKEEPER = 1
GK_ZONE_DEPTH   = 120

CHEAT_SEQUENCE = [b'c', b'h', b'e', b'a', b't']


ST_COUNTDOWN   = 0
ST_PLAYING     = 1
ST_GOAL_SCORED = 2
ST_MATCH_OVER  = 3
ST_PAUSED      = 4

AI_ST_DEFEND  = 0
AI_ST_CHASE   = 1
AI_ST_ATTACK  = 2
AI_ST_RECOVER = 3


game_state       = ST_COUNTDOWN
countdown_timer  = COUNTDOWN_SECS
goal_flash_timer = 0.0
goal_scorer      = ""
pre_pause_state  = ST_PLAYING

score_blue = 0
score_red  = 0
time_left  = MATCH_TIME
last_time  = time.time()
dt         = 0.016


player_x     = 0.0;  player_y     = -180.0; player_z  = 0.0
player_angle = 0.0;  player_speed = 0.0;    player_vz = 0.0
player_boost = BOOST_MAX;  player_hp = HP_MAX
player_is_boosting = False
player_ram_cd = 0.0; player_is_ramming = False; player_ram_timer = 0.0
player_respawn = 0.0
player_car_type = 0
player_mode     = MODE_ATTACK

cheat_active = False
cheat_buffer = []

current_arena = 0


ball_x = 0.0; ball_y = 0.0; ball_z = BALL_R
ball_vx = 0.0; ball_vy = 0.0; ball_vz = 0.0


ai_x = 0.0; ai_y = 250.0; ai_z = 0.0
ai_angle = 180.0; ai_speed = 0.0
ai_state = AI_ST_DEFEND
ai_hp = HP_MAX; ai_respawn = 0.0


player_trail = []
ai_trail     = []
particles    = []

cam_x = 0.0; cam_y = -180.0 - CAM_DIST; cam_z = CAM_HEIGHT

key_press_time = {}
special_press_time = {}
mouse_turn_left = False
mouse_turn_right = False


def lerp(a, b, t):    return a + (b - a) * min(t, 1.0)
def clamp(v, lo, hi): return max(lo, min(hi, v))
def dist2d(x1, y1, x2, y2): return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
def dist3d(x1, y1, z1, x2, y2, z2): return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2)
def forward_vec(deg):
    r = math.radians(deg)
    return (-math.sin(r), math.cos(r))
def get_hp_max(): return CAR_TYPES[player_car_type]["hp"]

def is_key_down(k):
    return (time.time() - key_press_time.get(k, 0)) < KEY_TIMEOUT

def is_special_down(k):
    return (time.time() - special_press_time.get(k, 0)) < KEY_TIMEOUT


def draw_text(x, y, text, r=1.0, g=1.0, b=1.0, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(r, g, b)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_W, 0, WINDOW_H)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_floor():
    s = ARENA_STYLES[current_arena]
    c1, c2 = s["floor1"], s["floor2"]
    tile = 40
    for ix in range(int(-ARENA_HX), int(ARENA_HX), tile):
        for iy in range(int(-ARENA_HY), int(ARENA_HY), tile):
            glColor3f(*(c1 if ((ix // tile) + (iy // tile)) % 2 == 0 else c2))
            x1 = min(ix + tile, ARENA_HX)
            y1 = min(iy + tile, ARENA_HY)
            glBegin(GL_QUADS)
            glVertex3f(ix, iy, 0); glVertex3f(x1, iy, 0)
            glVertex3f(x1, y1, 0); glVertex3f(ix, y1, 0)
            glEnd()

def draw_field_markings():
    glColor3f(*ARENA_STYLES[current_arena]["mark"])
    glLineWidth(2)
    glBegin(GL_LINES)
    glVertex3f(-ARENA_HX, 0, 0.2); glVertex3f(ARENA_HX, 0, 0.2)
    glEnd()
    glBegin(GL_LINES)
    for i in range(48):
        a1 = math.radians(i * 7.5)
        a2 = math.radians((i + 1) * 7.5)
        glVertex3f(math.cos(a1) * 55, math.sin(a1) * 55, 0.2)
        glVertex3f(math.cos(a2) * 55, math.sin(a2) * 55, 0.2)
    glEnd()
    glPointSize(5)
    glBegin(GL_POINTS)
    glVertex3f(0, 0, 0.3)
    glEnd()
    pw, pd = 120, 80
    for sign in (-1, 1):
        gy = sign * ARENA_HY
        y_far = gy - sign * pd
        glBegin(GL_LINES)
        glVertex3f(-pw, gy, 0.2); glVertex3f(pw, gy, 0.2)
        glVertex3f(pw, gy, 0.2); glVertex3f(pw, y_far, 0.2)
        glVertex3f(pw, y_far, 0.2); glVertex3f(-pw, y_far, 0.2)
        glVertex3f(-pw, y_far, 0.2); glVertex3f(-pw, gy, 0.2)
        glEnd()

def draw_walls():
    h = WALL_H
    s = ARENA_STYLES[current_arena]
    glColor3f(*s["wall"])
    for sx in (-ARENA_HX, ARENA_HX):
        glBegin(GL_QUADS)
        glVertex3f(sx, -ARENA_HY, 0); glVertex3f(sx, ARENA_HY, 0)
        glVertex3f(sx, ARENA_HY, h);  glVertex3f(sx, -ARENA_HY, h)
        glEnd()
    for sign, ck in [(-1, "wblue"), (1, "wred")]:
        gy = sign * ARENA_HY
        glColor3f(*s[ck])
        glBegin(GL_QUADS)
        glVertex3f(-ARENA_HX, gy, 0); glVertex3f(-GOAL_HW, gy, 0)
        glVertex3f(-GOAL_HW, gy, h);  glVertex3f(-ARENA_HX, gy, h)
        glEnd()
        glBegin(GL_QUADS)
        glVertex3f(GOAL_HW, gy, 0); glVertex3f(ARENA_HX, gy, 0)
        glVertex3f(ARENA_HX, gy, h); glVertex3f(GOAL_HW, gy, h)
        glEnd()
        if GOAL_H < h:
            glBegin(GL_QUADS)
            glVertex3f(-GOAL_HW, gy, GOAL_H); glVertex3f(GOAL_HW, gy, GOAL_H)
            glVertex3f(GOAL_HW, gy, h);       glVertex3f(-GOAL_HW, gy, h)
            glEnd()

def draw_goal_frame(gy, r, g, b):
    glColor3f(r, g, b)
    for gx in (-GOAL_HW, GOAL_HW):
        glPushMatrix()
        glTranslatef(gx, gy, 0)
        gluCylinder(gluNewQuadric(), 2.5, 2.5, GOAL_H, 8, 1)
        glPopMatrix()
    glLineWidth(3)
    glBegin(GL_LINES)
    glVertex3f(-GOAL_HW, gy, GOAL_H); glVertex3f(GOAL_HW, gy, GOAL_H)
    glEnd()
    sign = -1 if gy < 0 else 1
    by = gy - sign * GOAL_DEPTH
    glColor3f(r * 0.4, g * 0.4, b * 0.4)
    glLineWidth(1)
    glBegin(GL_LINES)
    for ix in range(int(-GOAL_HW), int(GOAL_HW) + 1, 14):
        glVertex3f(ix, gy, 0);  glVertex3f(ix, by, 0)
        glVertex3f(ix, by, 0);  glVertex3f(ix, by, GOAL_H)
    for iz in range(0, int(GOAL_H) + 1, 10):
        glVertex3f(-GOAL_HW, by, iz); glVertex3f(GOAL_HW, by, iz)
    for xp in (-GOAL_HW, GOAL_HW):
        for iz in range(0, int(GOAL_H) + 1, 10):
            glVertex3f(xp, gy, iz); glVertex3f(xp, by, iz)
    glEnd()

def draw_arena_decorations():
    if current_arena == 1:
        glColor3f(0.50, 0.30, 0.15)
        for sx in (-ARENA_HX + 15, ARENA_HX - 15):
            for iy in range(-300, 301, 150):
                glPushMatrix()
                glTranslatef(sx, iy, 0)
                gluCylinder(gluNewQuadric(), 8, 8, 20, 8, 1)
                glPopMatrix()
        glLineWidth(4); glColor3f(0.9, 0.8, 0.1)
        for sx in (-ARENA_HX + 0.5, ARENA_HX - 0.5):
            glBegin(GL_LINES)
            for iy in range(-380, 381, 40):
                glVertex3f(sx, iy, WALL_H - 3)
                glVertex3f(sx, iy + 20, WALL_H - 3)
            glEnd()
    elif current_arena == 2:
        pts = [(-ARENA_HX + 10, -ARENA_HY + 10), (ARENA_HX - 10, -ARENA_HY + 10),
               (-ARENA_HX + 10, ARENA_HY - 10),  (ARENA_HX - 10, ARENA_HY - 10),
               (-ARENA_HX + 10, 0), (ARENA_HX - 10, 0)]
        for px, py in pts:
            glColor3f(0.1, 0.8, 1.0); glLineWidth(3)
            glBegin(GL_LINES)
            glVertex3f(px, py, 0); glVertex3f(px, py, WALL_H + 10)
            glEnd()
            glPushMatrix()
            glTranslatef(px, py, WALL_H + 10)
            gluSphere(gluNewQuadric(), 4, 8, 8)
            glPopMatrix()
        glColor3f(0.9, 0.1, 0.9); glLineWidth(2)
        glBegin(GL_LINES)
        glVertex3f(-ARENA_HX, -ARENA_HY, 0.4); glVertex3f( ARENA_HX, -ARENA_HY, 0.4)
        glVertex3f( ARENA_HX, -ARENA_HY, 0.4); glVertex3f( ARENA_HX,  ARENA_HY, 0.4)
        glVertex3f( ARENA_HX,  ARENA_HY, 0.4); glVertex3f(-ARENA_HX,  ARENA_HY, 0.4)
        glVertex3f(-ARENA_HX,  ARENA_HY, 0.4); glVertex3f(-ARENA_HX, -ARENA_HY, 0.4)
        glEnd()

def draw_gk_zone():
    if player_mode != MODE_GOALKEEPER: return
    gk_y = -ARENA_HY + GK_ZONE_DEPTH
    glColor3f(0.3, 1.0, 0.3); glLineWidth(3)
    glBegin(GL_LINES)
    glVertex3f(-ARENA_HX, gk_y, 0.5); glVertex3f(ARENA_HX, gk_y, 0.5)
    glEnd()

def draw_arena():
    draw_floor()
    draw_field_markings()
    draw_walls()
    draw_goal_frame(-ARENA_HY, 0.25, 0.25, 0.85)
    draw_goal_frame( ARENA_HY, 0.85, 0.25, 0.25)
    draw_arena_decorations()
    draw_gk_zone()


def draw_car(x, y, z, angle, cr, cg, cb, car_type=0):
    bsx, bsy, bsz = (0.85, 1.15, 0.85) if car_type == 1 else ((1.20, 1.05, 1.15) if car_type == 2 else (1.0, 1.0, 1.0))
    cw = CAR_WID * bsx; cl = CAR_LEN * bsy; ch = CAR_HGT * bsz

    glPushMatrix()
    glTranslatef(x, y, z + ch * 0.5 + 3)
    glRotatef(angle, 0, 0, 1)

    glColor3f(cr, cg, cb)
    glPushMatrix(); glScalef(cw, cl, ch); glutSolidCube(1); glPopMatrix()

    glColor3f(cr * 0.65, cg * 0.65, cb * 0.65)
    glPushMatrix(); glTranslatef(0, -2, ch * 0.55)
    glScalef(cw * 0.65, cl * 0.42, ch * 0.45); glutSolidCube(1); glPopMatrix()

    glColor3f(0.25, 0.25, 0.25)
    glPushMatrix(); glTranslatef(0, cl * 0.5 + 1.5, -1.5)
    glScalef(cw + 2, 3, ch * 0.5); glutSolidCube(1); glPopMatrix()

    glColor3f(0.12, 0.12, 0.12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            glPushMatrix()
            glTranslatef(sx * (cw * 0.5 + 2), sy * (cl * 0.5 - 5), -ch * 0.35)
            glScalef(3, 5, 5); glutSolidCube(1); glPopMatrix()

    glColor3f(1.0, 1.0, 0.7)
    for sx in (-1, 1):
        glPushMatrix()
        glTranslatef(sx * (cw * 0.35), cl * 0.5 + 1.6, 1)
        glScalef(2.5, 0.5, 2); glutSolidCube(1); glPopMatrix()

    glColor3f(1.0, 0.15, 0.05)
    for sx in (-1, 1):
        glPushMatrix()
        glTranslatef(sx * (cw * 0.35), -cl * 0.5 - 0.5, 0.5)
        glScalef(2, 0.5, 1.5); glutSolidCube(1); glPopMatrix()

    if car_type == 2:
        glColor3f(0.30, 0.30, 0.30)
        glPushMatrix(); glTranslatef(0, -cl * 0.45, ch * 0.6)
        glScalef(cw * 0.9, 2, 3); glutSolidCube(1); glPopMatrix()
        for sx in (-1, 1):
            glPushMatrix(); glTranslatef(sx * cw * 0.35, -cl * 0.45, ch * 0.3)
            glScalef(1.5, 1.5, ch * 0.35); glutSolidCube(1); glPopMatrix()
    elif car_type == 1:
        glColor3f(cr * 0.8, cg * 0.8, cb * 0.8)
        glPushMatrix(); glTranslatef(0, -cl * 0.48, ch * 0.5)
        glScalef(cw * 0.5, 1.5, 2); glutSolidCube(1); glPopMatrix()

    glPopMatrix()

def draw_ball():
    glPushMatrix()
    glTranslatef(ball_x, ball_y, ball_z)
    glColor3f(0.1, 0.1, 0.1)
    glBegin(GL_TRIANGLES)
    for i in range(16):
        a1 = math.radians(i * 22.5)
        a2 = math.radians((i + 1) * 22.5)
        glVertex3f(0, 0, -ball_z + 0.1)
        glVertex3f(math.cos(a1) * BALL_R * 0.8, math.sin(a1) * BALL_R * 0.8, -ball_z + 0.1)
        glVertex3f(math.cos(a2) * BALL_R * 0.8, math.sin(a2) * BALL_R * 0.8, -ball_z + 0.1)
    glEnd()
    glColor3f(1.0, 0.95, 0.3)
    gluSphere(gluNewQuadric(), BALL_R, 16, 16)
    glPopMatrix()


def spawn_goal_particles(scorer):
    global particles
    gy = ARENA_HY if scorer == "BLUE" else -ARENA_HY
    for _ in range(40):
        px = random.uniform(-GOAL_HW, GOAL_HW)
        pz = random.uniform(5, GOAL_H)
        vx = random.uniform(-80, 80)
        vy = random.uniform(-40, 40)
        vz = random.uniform(30, 120)
        c = (random.uniform(0.2, 0.5), random.uniform(0.3, 0.6), 1.0) if scorer == "BLUE" else (1.0, random.uniform(0.2, 0.5), random.uniform(0.1, 0.3))
        particles.append([px, gy, pz, vx, vy, vz, c, 2.0])

def update_particles():
    global particles
    alive = []
    for p in particles:
        p[0] += p[3] * dt; p[1] += p[4] * dt; p[2] += p[5] * dt
        p[5] -= 200 * dt; p[7] -= dt
        if p[7] > 0 and p[2] > 0: alive.append(p)
    particles = alive

def draw_particles():
    if not particles: return
    glPointSize(4)
    glBegin(GL_POINTS)
    for p in particles:
        a = clamp(p[7], 0, 1)
        glColor3f(p[6][0] * a, p[6][1] * a, p[6][2] * a)
        glVertex3f(p[0], p[1], p[2])
    glEnd()

def draw_trails():
    now = time.time()
    for trail, r, g, b in [(player_trail, 0.3, 0.5, 1.0), (ai_trail, 1.0, 0.3, 0.2)]:
        if len(trail) < 2: continue
        glLineWidth(2)
        glBegin(GL_LINES)
        for i in range(len(trail) - 1):
            p1, p2 = trail[i], trail[i + 1]
            a = clamp(1.0 - (now - p1[3]) / TRAIL_LIFETIME, 0.1, 1.0)
            glColor3f(r * a, g * a, b * a)
            glVertex3f(p1[0], p1[1], 0.3)
            glVertex3f(p2[0], p2[1], 0.3)
        glEnd()

def setupCamera():
    global cam_x, cam_y, cam_z
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, WINDOW_W / WINDOW_H, 1.0, 2000.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if player_mode == MODE_GOALKEEPER:
        tgt_x = player_x * 0.3
        tgt_y = -ARENA_HY - 80
        tgt_z = 90
        lx, ly, lz = ball_x * 0.4, 0.0, 15.0
    else:
        fx, fy = forward_vec(player_angle)
        tgt_x = player_x - fx * CAM_DIST
        tgt_y = player_y - fy * CAM_DIST
        tgt_z = player_z + CAM_HEIGHT
        lx, ly, lz = player_x, player_y, player_z + 10

    s = min(dt * CAM_SMOOTH, 1.0)
    cam_x = lerp(cam_x, tgt_x, s)
    cam_y = lerp(cam_y, tgt_y, s)
    cam_z = lerp(cam_z, tgt_z, s)
    gluLookAt(cam_x, cam_y, cam_z, lx, ly, lz, 0, 0, 1)

def update_player():
    global player_x, player_y, player_z, player_angle, player_speed
    global player_vz, player_boost, player_hp
    global player_is_boosting, player_ram_cd, player_is_ramming, player_ram_timer
    global player_respawn

    ct = CAR_TYPES[player_car_type]
    ct_max = ct["max_spd"] * (1.3 if cheat_active else 1.0)
    ct_acc = ct["accel"] * (1.3 if cheat_active else 1.0)
    ct_turn = ct["turn"]
    ct_hp_max = ct["hp"]

    if player_respawn > 0:
        player_respawn -= dt; player_speed = 0; player_vz = 0
        if player_respawn <= 0: player_hp = ct_hp_max; player_respawn = 0
        return

    player_hp = ct_hp_max if cheat_active else min(player_hp + HP_REGEN * dt, ct_hp_max)
    if cheat_active:
        player_boost = BOOST_MAX

    player_is_boosting = False
    if is_key_down(b'b') and player_boost > 0:
        player_is_boosting = True
        if not cheat_active:
            player_boost = max(0.0, player_boost - BOOST_DRAIN * dt)
    else:
        player_boost = min(player_boost + BOOST_REGEN * dt, BOOST_MAX)

    if player_ram_cd > 0: player_ram_cd -= dt
    if player_is_ramming:
        player_ram_timer -= dt
        if player_ram_timer <= 0: player_is_ramming = False

    max_spd = ct_max * (BOOST_SPD_MULT if player_is_boosting else 1.0)
    w_down = is_key_down(b'w') or is_special_down(GLUT_KEY_UP)
    s_down = is_key_down(b's') or is_special_down(GLUT_KEY_DOWN)

    if w_down:
        player_speed += ct_acc * dt * 1.5
    elif s_down:
        player_speed -= CAR_BRAKE * dt

    turn = ct_turn * dt
    td = 1 if player_speed >= 0 else -1
    if is_key_down(b'a') or is_special_down(GLUT_KEY_LEFT) or mouse_turn_left: 
        player_angle += turn * td
    if is_key_down(b'd') or is_special_down(GLUT_KEY_RIGHT) or mouse_turn_right: 
        player_angle -= turn * td

    player_speed *= CAR_FRICTION
    player_speed = clamp(player_speed, -max_spd * 0.45, max_spd)
    if abs(player_speed) < 0.5: player_speed = 0

    player_z += player_vz * dt
    player_vz -= JUMP_GRAVITY * dt
    if player_z <= 0: player_z = 0; player_vz = 0

    fx, fy = forward_vec(player_angle)
    player_x += fx * player_speed * dt
    player_y += fy * player_speed * dt

    ox, oy = player_x, player_y
    player_x = clamp(player_x, -ARENA_HX + CAR_WID, ARENA_HX - CAR_WID)
    player_y = clamp(player_y, -ARENA_HY + CAR_LEN, ARENA_HY - CAR_LEN)
    if (player_x != ox or player_y != oy) and abs(player_speed) > DMG_SPEED_THR:
        if not cheat_active: player_hp -= DMG_WALL
        player_speed *= 0.5

    if player_mode == MODE_GOALKEEPER:
        gk_limit_y = -ARENA_HY + GK_ZONE_DEPTH
        if player_y > gk_limit_y:
            player_y = gk_limit_y
            player_speed *= 0.3

    if player_hp <= 0 and not cheat_active:
        player_hp = 0; player_respawn = RESPAWN_TIME
        player_x, player_y, player_z = 0.0, -180.0, 0.0
        player_angle = 0.0; player_speed = 0

    now = time.time()
    if abs(player_speed) > 30 or player_is_boosting:
        player_trail.append((player_x, player_y, player_z, now))
    while player_trail and (now - player_trail[0][3] > TRAIL_LIFETIME): player_trail.pop(0)
    while len(player_trail) > TRAIL_MAX_PTS: player_trail.pop(0)


def angle_toward(fx, fy, tx, ty): return math.degrees(math.atan2(-(tx - fx), ty - fy))

def steer_toward(cur, tgt, rate):
    diff = (tgt - cur + 180) % 360 - 180
    mx = rate * dt
    return tgt if abs(diff) < mx else cur + mx * (1 if diff > 0 else -1)

def update_ai():
    global ai_x, ai_y, ai_z, ai_angle, ai_speed, ai_state, ai_hp, ai_respawn
    if ai_respawn > 0:
        ai_respawn -= dt; ai_speed = 0
        if ai_respawn <= 0: ai_hp = HP_MAX; ai_respawn = 0
        return
    ai_hp = min(ai_hp + HP_REGEN * dt, HP_MAX)
    speed_cap = AI_MAX_SPD * (0.35 if cheat_active else 1.0)
    ball_dist = dist2d(ai_x, ai_y, ball_x, ball_y)

    if (ARENA_HY - ball_y) < 200: ai_state = AI_ST_DEFEND
    elif ball_dist < AI_ATTACK_R: ai_state = AI_ST_ATTACK
    elif ball_dist < AI_CHASE_R:  ai_state = AI_ST_CHASE
    else:                         ai_state = AI_ST_RECOVER

    if ai_state == AI_ST_DEFEND:
        tx = clamp(ball_x * 0.6, -GOAL_HW + 10, GOAL_HW - 10)
        ty = ARENA_HY - 60
        if ball_dist < 100: tx, ty = ball_x, ball_y
        ds = speed_cap * 0.85
    elif ai_state == AI_ST_CHASE:
        tx, ty = ball_x, ball_y; ds = speed_cap
    elif ai_state == AI_ST_ATTACK:
        tx = ball_x; ty = ball_y + 30; ds = speed_cap
    else:
        tx, ty = 0, AI_DEFEND_Y; ds = speed_cap * 0.6

    ai_angle = steer_toward(ai_angle, angle_toward(ai_x, ai_y, tx, ty), AI_TURN)
    if dist2d(ai_x, ai_y, tx, ty) > 15: ai_speed += AI_ACCEL * dt
    else: ai_speed *= 0.90
    ai_speed = clamp(ai_speed * CAR_FRICTION, 0, ds)
    if ai_speed < 0.5: ai_speed = 0

    fx, fy = forward_vec(ai_angle)
    ai_x = clamp(ai_x + fx * ai_speed * dt, -ARENA_HX + CAR_WID, ARENA_HX - CAR_WID)
    ai_y = clamp(ai_y + fy * ai_speed * dt, -ARENA_HY + CAR_LEN, ARENA_HY - CAR_LEN)

    if ai_hp <= 0:
        ai_hp = 0; ai_respawn = RESPAWN_TIME
        ai_x, ai_y, ai_z = 0.0, 250.0, 0.0
        ai_angle = 180.0; ai_speed = 0

    now = time.time()
    if ai_speed > 30: ai_trail.append((ai_x, ai_y, ai_z, now))
    while ai_trail and (now - ai_trail[0][3] > TRAIL_LIFETIME): ai_trail.pop(0)
    while len(ai_trail) > TRAIL_MAX_PTS: ai_trail.pop(0)


def car_car_collision():
    global player_x, player_y, player_speed, player_hp, ai_x, ai_y, ai_speed, ai_hp
    d = dist2d(player_x, player_y, ai_x, ai_y)
    if 0.01 < d < CAR_CAR_COL:
        nx, ny = (ai_x - player_x) / d, (ai_y - player_y) / d
        overlap = CAR_CAR_COL - d
        push_mult = RAM_KNOCKBACK if player_is_ramming else 1.0

        player_x -= nx * overlap * (0.5 / push_mult)
        player_y -= ny * overlap * (0.5 / push_mult)
        ai_x     += nx * overlap * 0.5 * push_mult
        ai_y     += ny * overlap * 0.5 * push_mult

        dmg = (DMG_RAM if player_is_ramming else DMG_COLLISION) * clamp((abs(player_speed) + abs(ai_speed)) / 200.0, 0.5, 2.0)
        if not cheat_active: player_hp -= dmg * 0.5
        ai_hp -= dmg
        player_speed *= 0.5
        ai_speed     *= (0.3 if player_is_ramming else 0.5)

def update_ball():
    global ball_x, ball_y, ball_z, ball_vx, ball_vy, ball_vz
    ball_vz -= BALL_GRAVITY * dt
    if ball_z <= BALL_R + 0.5:
        ball_vx *= BALL_FRICTION; ball_vy *= BALL_FRICTION

    ball_x += ball_vx * dt; ball_y += ball_vy * dt; ball_z += ball_vz * dt

    if ball_z < BALL_R:
        ball_z = BALL_R; ball_vz = abs(ball_vz) * BALL_BOUNCE
        if abs(ball_vz) < 8: ball_vz = 0

    if ball_x < -ARENA_HX + BALL_R:
        ball_x = -ARENA_HX + BALL_R; ball_vx = abs(ball_vx) * BALL_BOUNCE
    elif ball_x > ARENA_HX - BALL_R:
        ball_x = ARENA_HX - BALL_R; ball_vx = -abs(ball_vx) * BALL_BOUNCE

    for sign in (-1, 1):
        wall_y = sign * ARENA_HY
        in_goal = (abs(ball_x) < GOAL_HW and ball_z < GOAL_H)
        if sign == -1 and ball_y < wall_y + BALL_R:
            if in_goal and ball_y < wall_y - GOAL_DEPTH:
                ball_y = wall_y - GOAL_DEPTH; ball_vy = abs(ball_vy) * BALL_BOUNCE
            elif not in_goal:
                ball_y = wall_y + BALL_R; ball_vy = abs(ball_vy) * BALL_BOUNCE
        elif sign == 1 and ball_y > wall_y - BALL_R:
            if in_goal and ball_y > wall_y + GOAL_DEPTH:
                ball_y = wall_y + GOAL_DEPTH; ball_vy = -abs(ball_vy) * BALL_BOUNCE
            elif not in_goal:
                ball_y = wall_y - BALL_R; ball_vy = -abs(ball_vy) * BALL_BOUNCE

    spd = math.sqrt(ball_vx**2 + ball_vy**2 + ball_vz**2)
    if spd > BALL_MAX_SPD:
        f = BALL_MAX_SPD / spd
        ball_vx *= f; ball_vy *= f; ball_vz *= f

def car_ball_collision(cx, cy, cz, c_angle, c_speed, boosting=False, hm=1.8):
    global ball_vx, ball_vy, ball_vz, ball_x, ball_y
    car_center_z = cz + CAR_HGT * 0.5 + 3
    d = dist3d(cx, cy, car_center_z, ball_x, ball_y, ball_z)
    col_dist = CAR_COL_R + BALL_R

    if 0.01 < d < col_dist:
        dx, dy, dz = (ball_x - cx) / d, (ball_y - cy) / d, (ball_z - car_center_z) / d
        ball_x = cx + dx * col_dist; ball_y = cy + dy * col_dist

        strength = max(abs(c_speed), 60) * hm * (BOOST_HIT_MULT if boosting else 1.0) * (1.8 if cheat_active else 1.0)
        fx, fy = forward_vec(c_angle)
        ball_vx = dx * strength + fx * abs(c_speed) * 0.5
        ball_vy = dy * strength + fy * abs(c_speed) * 0.5
        ball_vz += max(dz, 0.15) * strength * 0.35
        return True
    return False

def check_goals():
    global game_state, goal_flash_timer, goal_scorer, score_blue, score_red
    if ball_y > ARENA_HY + BALL_R and abs(ball_x) < GOAL_HW:
        score_blue += 1; goal_scorer = "BLUE"
        game_state = ST_GOAL_SCORED; goal_flash_timer = 2.5
        spawn_goal_particles("BLUE")
    elif ball_y < -ARENA_HY - BALL_R and abs(ball_x) < GOAL_HW:
        score_red += 1; goal_scorer = "RED"
        game_state = ST_GOAL_SCORED; goal_flash_timer = 2.5
        spawn_goal_particles("RED")

def reset_kickoff():
    global player_x, player_y, player_z, player_angle, player_speed
    global player_vz, player_boost, player_hp
    global player_is_boosting, player_ram_cd, player_is_ramming, player_ram_timer
    global player_respawn, ball_x, ball_y, ball_z, ball_vx, ball_vy, ball_vz
    global ai_x, ai_y, ai_z, ai_angle, ai_speed, ai_state, ai_hp, ai_respawn

    player_x, player_y, player_z = 0.0, -180.0, 0.0
    player_angle = 0.0; player_speed = 0.0; player_vz = 0.0
    player_boost = BOOST_MAX; player_hp = get_hp_max()
    player_is_boosting = False
    player_ram_cd = 0.0; player_is_ramming = False; player_ram_timer = 0.0
    player_respawn = 0.0

    ball_x, ball_y, ball_z = 0.0, 0.0, BALL_R
    ball_vx = ball_vy = ball_vz = 0.0

    ai_x, ai_y, ai_z = 0.0, 250.0, 0.0
    ai_angle = 180.0; ai_speed = 0.0; ai_state = AI_ST_DEFEND
    ai_hp = HP_MAX; ai_respawn = 0.0
    player_trail.clear(); ai_trail.clear()

def update_timer():
    global time_left, game_state
    if not cheat_active: time_left -= dt
    if time_left <= 0: time_left = 0; game_state = ST_MATCH_OVER


def draw_bar(x, y, w, h, val, mx, r, g, b, label=""):
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    gluOrtho2D(0, WINDOW_W, 0, WINDOW_H)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    glDisable(GL_DEPTH_TEST)

    glColor3f(0.15, 0.15, 0.15)
    glBegin(GL_QUADS)
    glVertex2f(x, y); glVertex2f(x + w, y); glVertex2f(x + w, y + h); glVertex2f(x, y + h)
    glEnd()

    fw = clamp(val / mx, 0, 1) * w
    glColor3f(r, g, b)
    glBegin(GL_QUADS)
    glVertex2f(x, y); glVertex2f(x + fw, y); glVertex2f(x + fw, y + h); glVertex2f(x, y + h)
    glEnd()

    glColor3f(0.5, 0.5, 0.5)
    glBegin(GL_LINES)
    glVertex2f(x, y); glVertex2f(x + w, y)
    glVertex2f(x + w, y); glVertex2f(x + w, y + h)
    glVertex2f(x + w, y + h); glVertex2f(x, y + h)
    glVertex2f(x, y + h); glVertex2f(x, y)
    glEnd()

    glEnable(GL_DEPTH_TEST)
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    if label: draw_text(x - 55, y + 1, label, r, g, b)

def draw_radar():
    rx, ry, rs = RADAR_X, RADAR_Y, RADAR_SIZE
    cx_r = rx + rs // 2; cy_r = ry + rs // 2

    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    gluOrtho2D(0, WINDOW_W, 0, WINDOW_H)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    glDisable(GL_DEPTH_TEST)

    glColor3f(0.05, 0.15, 0.05)
    glBegin(GL_QUADS)
    glVertex2f(rx, ry); glVertex2f(rx + rs, ry); glVertex2f(rx + rs, ry + rs); glVertex2f(rx, ry + rs)
    glEnd()

    glColor3f(0.12, 0.12, 0.28)
    glBegin(GL_QUADS)
    glVertex2f(rx, ry); glVertex2f(rx + rs, ry); glVertex2f(rx + rs, cy_r - 8); glVertex2f(rx, cy_r - 8)
    glEnd()

    glColor3f(0.28, 0.12, 0.12)
    glBegin(GL_QUADS)
    glVertex2f(rx, cy_r + 8); glVertex2f(rx + rs, cy_r + 8); glVertex2f(rx + rs, ry + rs); glVertex2f(rx, ry + rs)
    glEnd()

    glColor3f(0.45, 0.45, 0.45); glLineWidth(1)
    glBegin(GL_LINES)
    glVertex2f(rx, ry); glVertex2f(rx + rs, ry)
    glVertex2f(rx + rs, ry); glVertex2f(rx + rs, ry + rs)
    glVertex2f(rx + rs, ry + rs); glVertex2f(rx, ry + rs)
    glVertex2f(rx, ry + rs); glVertex2f(rx, ry)
    glEnd()

    glColor3f(0.25, 0.25, 0.25)
    glBegin(GL_LINES); glVertex2f(rx, cy_r); glVertex2f(rx + rs, cy_r); glEnd()

    def dot(wx, wy, r, g, b, sz=6):
        dx = clamp(cx_r + wx * RADAR_SCALE, rx + 2, rx + rs - 2)
        dy = clamp(cy_r + wy * RADAR_SCALE, ry + 2, ry + rs - 2)
        glPointSize(sz); glColor3f(r, g, b)
        glBegin(GL_POINTS); glVertex2f(dx, dy); glEnd()

    dot(player_x, player_y, 0.3, 0.5, 1.0, 6)
    dot(ai_x, ai_y, 1.0, 0.3, 0.3, 6)
    dot(ball_x, ball_y, 1.0, 1.0, 0.3, 7)

    glEnable(GL_DEPTH_TEST)
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    draw_text(rx, ry + rs + 6, "RADAR", 0.7, 0.7, 0.7)

def draw_hud():
    mins, secs = int(time_left) // 60, int(time_left) % 60
    draw_text(25, WINDOW_H - 40, f"BLUE  {score_blue}  :  {score_red}  RED", 1, 1, 1)
    draw_text(25, WINDOW_H - 65, f"TIME  {mins:02d}:{secs:02d}", *(1.0, 0.5, 0.2) if cheat_active else (1.0, 1.0, 0.3))

    bd = int(dist2d(player_x, player_y, ball_x, ball_y))
    draw_text(25, WINDOW_H - 90, f"BALL: {bd}m  SPD: {int(abs(player_speed))}", 0.8, 0.8, 0.8)

    draw_bar(75, 68, 180, 16, player_hp, get_hp_max(), 0.2, 0.9, 0.2, "HP")
    draw_bar(75, 42, 180, 16, player_boost, BOOST_MAX, 0.2, 0.6, 1.0, "BOOST")
    if player_is_boosting: draw_text(270, 68, "BOOST!", 0.2, 0.8, 1.0)
    if player_is_ramming:  draw_text(270, 42, "RAM!", 1.0, 0.5, 0.0)
    if player_respawn > 0: draw_text(WINDOW_W // 2 - 80, WINDOW_H // 2, "RESPAWNING...", 1, 0.5, 0.2)

    if cheat_active:
        draw_text(WINDOW_W // 2 - 90, WINDOW_H - 45, "CHEAT MODE ACTIVE", 1.0, 0.2, 0.2)

    if game_state == ST_COUNTDOWN:
        n = int(math.ceil(countdown_timer))
        draw_text(WINDOW_W // 2 - 10, WINDOW_H // 2, str(n) if n > 0 else "GO!", 1, 1, 0)
    elif game_state == ST_GOAL_SCORED:
        draw_text(WINDOW_W // 2 - 50, WINDOW_H // 2 + 20, "G O A L !", 1, 1, 0)
        draw_text(WINDOW_W // 2 - 70, WINDOW_H // 2 - 10, f"{goal_scorer} SCORES!", *(0.3, 0.5, 1) if goal_scorer == "BLUE" else (1, 0.3, 0.3))
    elif game_state == ST_MATCH_OVER:
        draw_text(WINDOW_W // 2 - 60, WINDOW_H // 2 + 30, "MATCH OVER", 1, 1, 1)
        w_txt = "YOU WIN!" if score_blue > score_red else ("YOU LOSE!" if score_red > score_blue else "DRAW!")
        draw_text(WINDOW_W // 2 - 45, WINDOW_H // 2, w_txt, 1, 1, 0)
        draw_text(WINDOW_W // 2 - 90, WINDOW_H // 2 - 30, "Press R to restart", 0.7, 0.7, 0.7)
    elif game_state == ST_PAUSED:
        draw_text(WINDOW_W // 2 - 40, WINDOW_H // 2, "PAUSED", 1, 1, 1)

    draw_radar()
    draw_text(25, 16, "W/S: Drive  LMB: Turn Left  RMB: Turn Right  A/D: Steer  B: Boost  SPACE: Jump  Q: Ram  M: Mode  P: Pause", 0.5, 0.5, 0.5)


def keyboardListener(key, x, y):
    global game_state, time_left, score_blue, score_red, player_vz, player_speed
    global player_boost, player_ram_cd, player_is_ramming, player_ram_timer
    global player_car_type, current_arena, player_mode, cheat_active, cheat_buffer
    global player_hp, pre_pause_state, countdown_timer

    now = time.time()
    key_press_time[key] = now

    if key in (b'c', b'C'):
        cheat_active = not cheat_active
        if cheat_active:
            player_hp = get_hp_max()
            player_boost = BOOST_MAX
        print(f"[CHEAT MODE] {'ACTIVE' if cheat_active else 'DEACTIVATED'}")

    if key == b'p':
        if game_state == ST_PAUSED: game_state = pre_pause_state
        elif game_state in (ST_PLAYING, ST_COUNTDOWN):
            pre_pause_state = game_state; game_state = ST_PAUSED
        return

    if key == b' ' and player_z <= 0.01 and player_respawn <= 0 and game_state == ST_PLAYING:
        player_vz = JUMP_VZ

    if key == b'q' and game_state == ST_PLAYING and player_ram_cd <= 0 and player_boost >= RAM_COST and player_respawn <= 0:
        player_is_ramming = True; player_ram_timer = 0.25; player_ram_cd = RAM_COOLDOWN
        if not cheat_active: player_boost -= RAM_COST
        player_speed = max(player_speed, RAM_IMPULSE)

    if key == b'1': player_car_type = 1; player_hp = CAR_TYPES[1]["hp"]
    elif key == b'2': player_car_type = 2; player_hp = CAR_TYPES[2]["hp"]
    elif key == b'3': player_car_type = 0; player_hp = CAR_TYPES[0]["hp"]

    if key == b'z':
        current_arena = (current_arena + 1) % 3

    if key == b'm':
        player_mode = MODE_GOALKEEPER if player_mode == MODE_ATTACK else MODE_ATTACK

    if key == b'r':
        if game_state == ST_MATCH_OVER:
            score_blue, score_red = 0, 0
            time_left = MATCH_TIME; countdown_timer = COUNTDOWN_SECS
            game_state = ST_COUNTDOWN
        reset_kickoff()

    if key == b'\x1b':
        glutLeaveMainLoop()

def specialKeyListener(key, x, y):
    special_press_time[key] = time.time()

def mouseListener(button, state, x, y):
    global mouse_turn_left, mouse_turn_right
    if button == GLUT_LEFT_BUTTON:
        mouse_turn_left = (state == GLUT_DOWN)
    elif button == GLUT_RIGHT_BUTTON:
        mouse_turn_right = (state == GLUT_DOWN)


def update_game():
    global dt, last_time, game_state, goal_flash_timer, countdown_timer
    now = time.time()
    dt = min(now - last_time, 0.05)
    last_time = now

    if game_state == ST_PAUSED: return

    if game_state == ST_COUNTDOWN:
        countdown_timer -= dt
        if countdown_timer <= -0.5: game_state = ST_PLAYING
        return

    if game_state == ST_PLAYING:
        update_player()
        update_ai()
        update_ball()
        car_ball_collision(player_x, player_y, player_z, player_angle, player_speed,
                           boosting=player_is_boosting, hm=CAR_TYPES[player_car_type]["hit"])
        car_ball_collision(ai_x, ai_y, ai_z, ai_angle, ai_speed, hm=HIT_POWER)
        car_car_collision()
        check_goals()
        update_timer()
    elif game_state == ST_GOAL_SCORED:
        goal_flash_timer -= dt
        update_particles()
        if goal_flash_timer <= 0:
            reset_kickoff()
            countdown_timer = COUNTDOWN_SECS
            game_state = ST_COUNTDOWN
    elif game_state == ST_MATCH_OVER:
        update_particles()

def idle():
    update_game()
    glutPostRedisplay()
    time.sleep(0.008) 

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WINDOW_W, WINDOW_H)
    setupCamera()
    draw_arena()
    draw_trails()
    pc = CAR_TYPES[player_car_type]["col"]
    draw_car(player_x, player_y, player_z, player_angle, pc[0], pc[1], pc[2], player_car_type)
    draw_car(ai_x, ai_y, ai_z, ai_angle, 0.85, 0.25, 0.20, 0)
    draw_ball()
    draw_particles()
    draw_hud()
    glutSwapBuffers()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_W, WINDOW_H)
    glutInitWindowPosition(40, 20)
    glutCreateWindow(b"Rocket Arena 3D")
    glEnable(GL_DEPTH_TEST)

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()

if __name__ == "__main__":
    main()