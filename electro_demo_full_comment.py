# 导入pygame库：用于窗口创建、绘图、键盘交互、动画渲染
import pygame
# 导入math数学库：用于弧度角度转换、三角函数计算坐标
import math
# 导入random随机库：生成烟花粒子随机位置、速度、颜色
import random

# ===================== 画布全局基础参数 =====================
# 窗口宽、高，单位：像素
WIDTH, HEIGHT = 800, 600
# FPS：每秒画面刷新帧数，60帧保证动画流畅
FPS = 60
# 旋转速度：math.radians(25) 代表每秒逆时针转动25度，转成程序需要的弧度单位
rotate_speed = math.radians(25)
# 杆件初始旋转角度：0弧度（0°）
start_rad = 0
# 杆件最大旋转终止角度：45°，转弧度存储
end_rad = math.radians(45)
# origin：灰色直角导轨的顶点（屏幕窗口中心点），所有灰色杆件从该点延伸
origin = (WIDTH // 2, HEIGHT // 2)
# 灰色固定导轨的像素长度
gray_len = 180
# 红色可旋转杆件的像素长度
red_len = 255

# ===================== 颜色定义（RGB三色通道 0~255） =====================
# 背景色：深黑色
BG_COLOR = (20, 20, 20)
# 纯白色（用于中心转轴白点）
WHITE = (255, 255, 255)
# 灰色：固定导轨线条颜色
GUIDE_GRAY = (110, 110, 110)
# 红色：旋转金属杆件线条颜色
ROD_RED = (230, 40, 40)
# 绿色：数据文字提示颜色
TEXT_GREEN = (30, 200, 80)
# 烟花可用的彩色列表，粒子随机从中选取颜色
FIREWORK_COLORS = [(255,80,80),(80,255,80),(80,80,255),(255,255,80),(255,80,255),(80,255,255)]

# ===================== Pygame初始化模块 =====================
# 启动pygame所有内置功能（绘图、键盘、窗口、字体等，必须最先执行）
pygame.init()
# 创建可视化窗口，传入宽高元组
screen = pygame.display.set_mode((WIDTH, HEIGHT))
# 设置窗口左上角标题文字
pygame.display.set_caption("7-shape metal rod simulation")
# 创建帧率控制器，限制画面刷新速度
clock = pygame.time.Clock()
# 创建基础字体对象，None=使用系统默认无衬线字体，字号20
font_info = pygame.font.Font(None, 20)
# 大号提示字体，字号24，用于终点提醒
font_warn = pygame.font.Font(None, 24)

# ===================== 程序运行状态全局变量 =====================
# now_angle：红色杆件当前实时旋转角度（弧度），初始0°
now_angle = start_rad
# is_spinning：布尔标记，True=按住Z正在旋转，False=停止旋转
is_spinning = False
# is_finish：布尔标记，True=杆件到达45°终点，锁定旋转
is_finish = False
# game_run：主循环总开关，False时关闭窗口退出程序
game_run = True
# firework_particles：列表容器，存储所有烟花粒子数据，每个粒子是一组坐标、速度、颜色、存活时间
firework_particles = []

# ===================== 自定义工具函数1：极坐标转屏幕坐标 =====================
def get_point(center, length, rad):
    """
    输入：旋转中心点、杆件长度、旋转弧度
    返回：线条末端在屏幕上的(x,y)像素坐标
    屏幕坐标系特点：左上角(0,0)，X向右增大，Y向下增大；数学极坐标Y向上，因此sin前带负号修正方向
    """
    # 拆分中心点x、y坐标
    ox, oy = center
    # 水平偏移量：长度 × cos(弧度)
    px = ox + length * math.cos(rad)
    # 竖直偏移量：负号修正Y轴反向，长度 × sin(弧度)
    py = oy - length * math.sin(rad)
    # 返回线条终点像素坐标
    return (px, py)

# ===================== 自定义工具函数2：鞋带公式计算多边形像素面积 =====================
def calc_polygon_area(points):
    """
    输入：有序多边形顶点坐标列表（顺时针/逆时针排列）
    返回：多边形闭合图形的像素平方面积
    """
    # 面积累加初始值
    area = 0
    # 获取顶点总个数
    n = len(points)
    # 遍历每一组相邻顶点
    for i in range(n):
        # 当前顶点坐标
        x1, y1 = points[i]
        # 下一个顶点坐标；(i+1)%n 让最后一个顶点自动连接回第一个，闭合图形
        x2, y2 = points[(i+1)%n]
        # 鞋带公式核心累加项
        area += (x1 * y2) - (x2 * y1)
    # 取绝对值消除正负方向影响，除以2得到真实面积
    return abs(area) / 2

# ===================== 自定义工具函数3：生成烟花粒子 =====================
def create_firework(pos):
    """
    输入：烟花爆炸中心点坐标
    返回：80个粒子的完整数据列表
    """
    # 拆分爆炸中心点x、y
    px, py = pos
    # 空列表存放本次生成的所有粒子
    particle_list = []
    # 循环生成80颗粒子
    for _ in range(80):
        # 随机0~360°全方位散开（0~2π弧度）
        angle = random.uniform(0, math.pi*2)
        # 随机粒子飞行速度 2~6像素/帧
        speed = random.uniform(2,6)
        # x方向分速度：cos(角度) × 速度
        vx = math.cos(angle) * speed
        # y方向分速度：sin(角度) × 速度
        vy = math.sin(angle) * speed
        # 随机选取一种烟花颜色
        color = random.choice(FIREWORK_COLORS)
        # 粒子存活帧数：40~90帧，帧数耗尽粒子消失
        life = random.randint(40, 90)
        # 单颗粒子数据：[x坐标, y坐标, x速度, y速度, 颜色, 剩余存活帧数]
        particle_list.append([px, py, vx, vy, color, life])
    # 返回全部粒子数据
    return particle_list

# ===================== 预计算固定导轨端点（仅程序启动时执行1次） =====================
# point_A：灰色水平导轨右端点，0弧度=水平向右
point_A = get_point(origin, gray_len, 0)
# point_C：灰色竖直导轨上端点，90°=math.radians(90)，竖直向上
point_C = get_point(origin, gray_len, math.radians(90))
# red_pivot：红色杆件旋转支点，坐标 = 水平导轨右端X，竖直导轨上端Y，对应纸上(180,180)相对原点
red_pivot = (point_A[0], point_C[1])

# ===================== 程序主循环（每一帧重复执行所有代码） =====================
while game_run:
    # clock.tick(FPS)：限制最大帧率60，返回值是上一帧到当前帧的毫秒数
    delta_time = clock.tick(FPS) / 1000.0

    # 每帧第一步：填充全屏背景色，清空上一帧所有绘图内容，防止残影
    screen.fill(BG_COLOR)

    # ===================== 事件捕获模块：监听窗口、键盘操作 =====================
    for event in pygame.event.get():
        # 捕获点击窗口右上角关闭按钮事件
        if event.type == pygame.QUIT:
            # 关闭总开关，跳出循环结束程序
            game_run = False

        # 捕获【键盘按下瞬间】事件
        if event.type == pygame.KEYDOWN:
            # 判断按下的按键是R键
            if event.key == pygame.K_r:
                # 重置旋转角度回到初始0°
                now_angle = start_rad
                # 停止旋转标记
                is_spinning = False
                # 取消终点锁定状态
                is_finish = False
                # 清空所有烟花粒子，重置特效
                firework_particles = []
            # 判断按下Z键，且当前未到达终点，允许旋转
            if event.key == pygame.K_z and not is_finish:
                # 开启旋转标记，开始持续转动
                is_spinning = True

        # 捕获【键盘松开瞬间】事件
        if event.type == pygame.KEYUP:
            # 松开Z键，立刻停止旋转
            if event.key == pygame.K_z:
                is_spinning = False

    # ===================== 状态更新模块：更新旋转角度、触发烟花 =====================
    # 判断：正在旋转 + 未到达终点，执行角度累加
    if is_spinning and not is_finish:
        # 逆时针叠加角度：速度 × 帧间隔时间，保证不同帧率旋转速度一致
        now_angle += rotate_speed * delta_time
        # 判断角度超过最大45°，锁定终点
        if now_angle >= end_rad:
            # 强制限制角度等于45°，防止超范围
            now_angle = end_rad
            # 关闭旋转开关
            is_spinning = False
            # 开启终点锁定标记，Z键失效
            is_finish = True
            # 在控制台打印提示文字
            print("=== Rotation finished at 45 degrees ===")
            # 在红色旋转支点生成烟花粒子，追加到粒子列表
            firework_particles.extend(create_firework(red_pivot))

    # ===================== 绘图模块1：绘制两根红色旋转杆件 =====================
    # 红色水平段端点：基准角度180°（向左）叠加当前旋转角
    rod1_end = get_point(red_pivot, red_len, math.radians(180) + now_angle)
    # 红色斜杆端点：基准225°（左下方45°）叠加旋转角，与水平杆固定45°夹角
    rod2_end = get_point(red_pivot, red_len, math.radians(225) + now_angle)
    # 绘制第一条红线：起点=旋转支点，终点=水平杆末端，线条粗细4
    pygame.draw.line(screen, ROD_RED, red_pivot, rod1_end, 4)
    # 绘制第二条红线：起点=旋转支点，终点=斜杆末端，线条粗细4
    pygame.draw.line(screen, ROD_RED, red_pivot, rod2_end, 4)

    # ===================== 绘图模块2：绘制灰色固定直角导轨 =====================
    # 绘制水平灰色导轨：原点O → 右端点A，线条粗细3
    pygame.draw.line(screen, GUIDE_GRAY, origin, point_A, 3)
    # 绘制竖直灰色导轨：原点O → 上端点C，线条粗细3
    pygame.draw.line(screen, GUIDE_GRAY, origin, point_C, 3)

    # ===================== 绘图模块3：绘制两个旋转支点圆点标记 =====================
    # 灰色导轨中心O：白色实心圆，半径6
    pygame.draw.circle(screen, WHITE, origin, 6)
    # 红色杆件旋转支点：红色实心小圆，半径5
    pygame.draw.circle(screen, ROD_RED, red_pivot, 5)

    # ===================== 绘图模块4：实时计算并渲染闭合回路面积文字 =====================
    # 闭合四边形四个有序顶点：原点O、灰杆右端A、红色支点、红色斜杆末端
    loop_points = [origin, point_A, red_pivot, rod2_end]
    # 调用鞋带公式计算当前闭合图形像素面积
    current_area = calc_polygon_area(loop_points)
    # 渲染面积文字：文字内容、True=开启抗锯齿、文字颜色
    area_text = font_info.render(f"Closed Loop Area: {current_area:.1f}", True, TEXT_GREEN)
    # 将文字贴图绘制到窗口，左上角坐标(10,58)
    screen.blit(area_text, (10, 58))

    # ===================== 绘图模块5：左上角操作提示、角度文字 =====================
    # 渲染操作说明文字
    text_hint = font_info.render("Hold Z to rotate | Release Z to stop | Press R reset", True, WHITE)
    # 渲染实时角度文字，保留1位小数
    text_angle = font_info.render(f"Current Angle: {math.degrees(now_angle):.1f}° / 45°", True, TEXT_GREEN)
    # 绘制操作提示文字，坐标(10,8)
    screen.blit(text_hint, (10, 8))
    # 绘制实时角度文字，坐标(10,32)
    screen.blit(text_angle, (10, 32))

    # ===================== 绘图模块6：到达终点底部红色提示文字 =====================
    if is_finish:
        # 渲染终点提示大字
        finish_text = font_warn.render("Max angle reached, press R to restart", True, ROD_RED)
        # 水平居中计算：窗口宽度减去文字宽度，除以2得到X坐标，Y固定底部40像素
        screen.blit(finish_text, ((WIDTH - finish_text.get_width()) / 2, HEIGHT - 40))

    # ===================== 粒子动画更新+绘制：烟花特效 =====================
    # 临时列表，存放本帧存活的粒子
    new_particles = []
    # 遍历所有现存烟花粒子
    for p in firework_particles:
        # 拆分单颗粒子数据：x,y坐标、xy速度、颜色、剩余存活帧数
        x, y, vx, vy, color, life = p
        # 根据x速度更新水平坐标
        x += vx
        # 根据y速度更新竖直坐标
        y += vy
        # 模拟重力：竖直向下加速度，每帧y速度增加0.12
        vy += 0.12
        # 粒子剩余寿命减1帧
        life -= 1
        # 粒子还有存活时间，保留并绘制
        if life > 0:
            # 存入存活粒子列表
            new_particles.append([x, y, vx, vy, color, life])
            # 绘制单颗粒子小圆点，半径3
            pygame.draw.circle(screen, color, (int(x), int(y)), 3)
    # 用存活粒子覆盖原粒子列表，销毁寿命耗尽的粒子
    firework_particles = new_particles

    # ===================== 刷新整个窗口，把所有绘制内容渲染到屏幕 =====================
    pygame.display.update()

# 主循环结束，关闭pygame所有资源，释放窗口、字体、绘图内存
pygame.quit()