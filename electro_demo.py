import pygame
import math
import random

# 画布参数
WIDTH, HEIGHT = 800, 600
FPS = 60
# 旋转速度：逆时针转动
rotate_speed = math.radians(25)
# 旋转范围 0° ~ 45°
start_rad = 0
end_rad = math.radians(45)
# 灰色导轨直角顶点（全局原点O）
origin = (WIDTH // 2, HEIGHT // 2)
# 杆长区分：灰色180，红色255
gray_len = 180
red_len = 255

# 颜色配置
BG_COLOR = (20, 20, 20)
WHITE = (255, 255, 255)
GUIDE_GRAY = (110, 110, 110)
ROD_RED = (230, 40, 40)
TEXT_GREEN = (30, 200, 80)
FIREWORK_COLORS = [(255,80,80),(80,255,80),(80,80,255),(255,255,80),(255,80,255),(80,255,255)]

# Pygame初始化
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("7-shape metal rod simulation")
clock = pygame.time.Clock()
font_info = pygame.font.Font(None, 20)
font_warn = pygame.font.Font(None, 24)

# 运行状态变量
now_angle = start_rad
is_spinning = False
is_finish = False
game_run = True
# 烟花粒子列表
firework_particles = []

def get_point(center, length, rad):
    """极坐标转屏幕坐标，0度向右，90度向上"""
    ox, oy = center
    px = ox + length * math.cos(rad)
    py = oy - length * math.sin(rad)
    return (px, py)

def calc_polygon_area(points):
    """多边形面积计算公式（鞋带定理），输入坐标点列表"""
    area = 0
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i+1)%n]
        area += (x1 * y2) - (x2 * y1)
    return abs(area) / 2

def create_firework(pos):
    """生成烟花粒子"""
    px, py = pos
    particle_list = []
    for _ in range(80):
        angle = random.uniform(0, math.pi*2)
        speed = random.uniform(2,6)
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed
        color = random.choice(FIREWORK_COLORS)
        life = random.randint(40, 90)
        particle_list.append([px, py, vx, vy, color, life])
    return particle_list

# ========== 灰色固定导轨（顶点origin，长度180） ==========
point_A = get_point(origin, gray_len, 0)          # 水平向右灰杆末端
point_C = get_point(origin, gray_len, math.radians(90))  # 竖直向上灰杆末端
# 红色杆件的旋转中心：灰色两根导轨末端交点(180,180)相对原点
red_pivot = (point_A[0], point_C[1])

while game_run:
    delta_time = clock.tick(FPS) / 1000.0
    screen.fill(BG_COLOR)

    # 事件循环
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game_run = False
        # 按键按下
        if event.type == pygame.KEYDOWN:
            # R键重置：清空烟花、复位角度
            if event.key == pygame.K_r:
                now_angle = start_rad
                is_spinning = False
                is_finish = False
                firework_particles = []
            # Z键开始旋转，未到终点才生效
            if event.key == pygame.K_z and not is_finish:
                is_spinning = True
        # 松开Z停止旋转
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_z:
                is_spinning = False

    # 更新旋转角度（红色杆件绕自身支点逆时针增大角度）
    if is_spinning and not is_finish:
        now_angle += rotate_speed * delta_time
        if now_angle >= end_rad:
            now_angle = end_rad
            is_spinning = False
            is_finish = True
            print("=== Rotation finished at 45 degrees ===")
            # 到达终点，生成烟花，从红色旋转支点炸开
            firework_particles.extend(create_firework(red_pivot))

    # 2. 绘制红色杆件
    rod1_end = get_point(red_pivot, red_len, math.radians(180) + now_angle)
    rod2_end = get_point(red_pivot, red_len, math.radians(225) + now_angle)
    pygame.draw.line(screen, ROD_RED, red_pivot, rod1_end, 4)
    pygame.draw.line(screen, ROD_RED, red_pivot, rod2_end, 4)

    # 1. 绘制固定灰色直角导轨 OA OC
    pygame.draw.line(screen, GUIDE_GRAY, origin, point_A, 3)
    pygame.draw.line(screen, GUIDE_GRAY, origin, point_C, 3)

    # 标记两个直角顶点
    pygame.draw.circle(screen, WHITE, origin, 6)       # 灰色导轨顶点O
    pygame.draw.circle(screen, ROD_RED, red_pivot, 5)  # 红色杆件旋转支点

    # ========== 实时计算闭合回路面积 ==========
    # 闭合四边形顶点顺序：O原点 -> A -> 红色支点 -> rod2末端 -> 回到O
    loop_points = [origin, point_A, red_pivot, rod2_end]
    current_area = calc_polygon_area(loop_points)
    area_text = font_info.render(f"Closed Loop Area: {current_area:.1f}", True, TEXT_GREEN)
    screen.blit(area_text, (10, 58))

    # 顶部文字提示
    text_hint = font_info.render("Hold Z to rotate | Release Z to stop | Press R reset", True, WHITE)
    text_angle = font_info.render(f"Current Angle: {math.degrees(now_angle):.1f}° / 45°", True, TEXT_GREEN)
    screen.blit(text_hint, (10, 8))
    screen.blit(text_angle, (10, 32))

    # 到达终点底部提示
    if is_finish:
        finish_text = font_warn.render("Max angle reached, press R to restart", True, ROD_RED)
        screen.blit(finish_text, ((WIDTH - finish_text.get_width()) / 2, HEIGHT - 40))

    # ========== 更新并绘制烟花粒子 ==========
    new_particles = []
    for p in firework_particles:
        x, y, vx, vy, color, life = p
        x += vx
        y += vy
        vy += 0.12  # 重力下落
        life -= 1
        if life > 0:
            new_particles.append([x, y, vx, vy, color, life])
            pygame.draw.circle(screen, color, (int(x), int(y)), 3)
    firework_particles = new_particles

    pygame.display.update()

pygame.quit()