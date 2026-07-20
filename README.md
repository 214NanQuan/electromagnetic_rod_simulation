\## 项目介绍：电磁感应几何旋转可视化仿真
<img width="1579" height="524" alt="cb8277fb8958a9e4e561fd1208188bf" src="https://github.com/user-attachments/assets/cabeb4b6-06d0-4068-b024-fc41cf531d7d" />

\### 1. 项目背景

本项目是高中物理电磁感应选择题的动态可视化演示程序，原题为\*\*45°L型金属折杆绕定点逆时针旋转切割磁感线\*\*，用来直观观察：

1\. 旋转过程中闭合回路围成的面积实时变化；

2\. 杆件旋转0\~45°全过程的几何形态变化；

3\. 到达最大旋转角度后的完成提示与烟花动画反馈。



\### 2. 程序功能清单

1\. \*\*几何绘图\*\*

&#x20;  - 固定灰色直角导轨（长度180像素）；

&#x20;  - 可旋转红色折杆（长度255像素），初始一根水平向左、一根斜向左下，两根杆件固定45°夹角；

&#x20;  - 红色杆件以导轨右上角交点为旋转支点，逆时针0\~45°旋转。

2\. \*\*交互控制\*\*

&#x20;  - 按住 `Z`：杆件持续逆时针旋转；

&#x20;  - 松开 `Z`：立刻停止旋转；

&#x20;  - 按下 `R`：一键重置所有状态（角度归零、清空烟花粒子）；

&#x20;  - 旋转至45°自动锁死，无法继续转动。

3\. \*\*实时数据可视化\*\*

&#x20;  - 窗口左上角实时显示当前旋转角度；

&#x20;  - 实时计算并展示灰色导轨+红色杆件围成的闭合回路面积（单位：像素²）；

4\. \*\*动画反馈\*\*

&#x20;  - 杆件旋转到45°终点时，在旋转支点生成彩色烟花粒子特效，粒子带重力自然下落消散；

5\. \*\*界面提示\*\*

&#x20;  - 顶部操作文字提示；

&#x20;  - 到达终点时底部红色提示文字。



\### 3. 运行环境与安装教程

\#### 前置要求

\- 已安装 Python 3.8 及以上版本（推荐Anaconda环境）

\- VSCode / PyCharm 任意代码编辑器



\#### 步骤1：安装依赖库

打开终端执行安装 pygame：

```bash

pip install pygame

```

如果是conda虚拟环境：

```bash

conda install pygame

```



\#### 步骤2：运行代码

1\. 将代码保存为 `electro\_demo.py`；

2\. 终端切换到文件所在文件夹；

3\. 执行运行命令：

```bash

python electro\_demo.py

```

4\. 弹出黑色仿真窗口，鼠标点击窗口获取焦点后即可使用 `Z/R` 按键操作。



\---



\# 第二部分：新手Pygame入门教程（基于本项目拆解）

\## 一、Pygame整体运行逻辑核心（所有游戏/动画通用）

Pygame 所有程序都遵循固定「循环框架」，分为5大固定模块，本项目完整复用这套结构：

1\. \*\*初始化\*\*：加载库、创建画布窗口、设置字体/颜色/全局变量；

2\. \*\*主循环（Game Loop）\*\*：程序持续刷新的核心，每一帧重复执行；

3\. \*\*事件捕获\*\*：监听键盘、鼠标、关闭窗口等用户操作；

4\. \*\*状态更新\*\*：根据按键修改角度、粒子位置、旋转开关等变量；

5\. \*\*画面渲染\*\*：清空画布 → 绘制所有线条/文字/粒子 → 刷新屏幕；



基础模板通用结构：

```python

import pygame

\# 1. 初始化

pygame.init()

screen = pygame.display.set\_mode((宽,高))

clock = pygame.time.Clock()

game\_run = True

\# 2. 主循环

while game\_run:

&#x20;   # ① 事件监听

&#x20;   for event in pygame.event.get():

&#x20;       if event.type == pygame.QUIT:

&#x20;           game\_run = False

&#x20;   # ② 更新所有动态数据

&#x20;   # ③ 清空画布

&#x20;   screen.fill(背景色)

&#x20;   # ④ 绘制所有图形、文字

&#x20;   # ⑤ 刷新屏幕

&#x20;   pygame.display.update()

&#x20;   # 控制帧率

&#x20;   clock.tick(60)

pygame.quit()

```



\## 二、本项目分段代码新手讲解

\### 1. 画布、颜色、基础参数

```python

WIDTH, HEIGHT = 800, 600  # 窗口宽高像素

FPS = 60  # 每秒刷新60帧，控制动画流畅度

\# 颜色统一用RGB三元组 (红,绿,蓝)，数值范围0\~255

BG\_COLOR = (20, 20, 20) # 黑色背景

WHITE = (255, 255, 255) # 纯白色

```

新手知识点：

\- FPS 越高动画越顺滑，但占用性能越高，60是通用标准；

\- RGB 三个数值越小颜色越暗，(0,0,0)纯黑，(255,255,255)纯白。



\### 2. 窗口与字体初始化

```python

pygame.init() # 启动pygame全部模块（必须第一行执行）

screen = pygame.display.set\_mode((WIDTH, HEIGHT)) # 创建窗口

pygame.display.set\_caption("窗口标题") # 设置窗口左上角标题

clock = pygame.time.Clock() # 帧率控制器

font\_info = pygame.font.Font(None, 20) # 创建字体，None=系统默认无衬线字体，20=字号

```

新手踩坑点：

\- 字体使用 `SysFont("simhei",20)` 容易在Windows报字体读取报错，推荐 `Font(None, 字号)` 规避兼容问题。



\### 3. 坐标与极坐标转换函数（绘图核心）

```python

def get\_point(center, length, rad):

&#x20;   ox, oy = center

&#x20;   px = ox + length \* math.cos(rad)

&#x20;   py = oy - length \* math.sin(rad)

&#x20;   return (px, py)

```

新手必懂屏幕坐标规则：

1\. Pygame 画布左上角为 `(0,0)`，X轴向右增大，\*\*Y轴向下增大\*\*；

2\. 数学标准极坐标Y轴向上，所以公式里用 `oy - length \* math.sin(rad)` 抵消Y轴反向；

3\. `rad` 为弧度，`math.radians(45)` 可以把角度45°转换成程序需要的弧度。



\### 4. 图形绘制API（本项目全部绘图方法）

1\. \*\*直线\*\*：`pygame.draw.line(画布, 颜色, 起点坐标, 终点坐标, 线条粗细)`

&#x20;  ```python

&#x20;  pygame.draw.line(screen, GUIDE\_GRAY, origin, point\_A, 3)

&#x20;  ```

2\. \*\*实心圆点\*\*：`pygame.draw.circle(画布, 颜色, 圆心, 半径)`

&#x20;  ```python

&#x20;  pygame.draw.circle(screen, WHITE, origin, 6)

&#x20;  ```

3\. \*\*文字绘制\*\*（两步：渲染文字 → 贴到画布）

&#x20;  ```python

&#x20;  # 1. 文字渲染：render(文字, 抗锯齿, 文字颜色)

&#x20;  text = font\_info.render("提示文字", True, TEXT\_GREEN)

&#x20;  # 2. 贴到画布：blit(文字对象, (x,y)左上角坐标)

&#x20;  screen.blit(text, (10, 8))

&#x20;  ```



\### 5. 键盘事件监听逻辑

两种键盘检测方式，本项目用\*\*事件监听\*\*（精准区分按下/松开瞬间）：

```python

\# 键盘按下瞬间触发

if event.type == pygame.KEYDOWN:

&#x20;   if event.key == pygame.K\_z:

&#x20;       is\_spinning = True

\# 键盘松开瞬间触发

if event.type == pygame.KEYUP:

&#x20;   if event.key == pygame.K\_z:

&#x20;       is\_spinning = False

```

补充另一种实时按住检测（适合持续移动）：

```python

keys = pygame.key.get\_pressed()

if keys\[pygame.K\_z]:

&#x20;   # 持续按住Z执行代码

```



\### 6. 多边形面积计算（鞋带算法拓展）

```python

def calc\_polygon\_area(points):

&#x20;   area = 0

&#x20;   n = len(points)

&#x20;   for i in range(n):

&#x20;       x1, y1 = points\[i]

&#x20;       x2, y2 = points\[(i+1)%n]

&#x20;       area += (x1 \* y2) - (x2 \* y1)

&#x20;   return abs(area) / 2

```

新手理解：

\- `points` 是多边形顶点坐标列表，必须按顺时针/逆时针有序排列；

\- `(i+1)%n` 实现最后一个点自动连接回第一个点闭合图形；

\- 绝对值+除以2是鞋带公式固定计算步骤，输出图形像素面积。



\### 7. 粒子动画（烟花效果，进阶入门）

粒子动画通用模板：

1\. 用列表存储每一个粒子 `\[x坐标, y坐标, x速度, y速度, 颜色, 存活帧数]`；

2\. 每一帧遍历所有粒子，更新坐标、减少存活时间；

3\. 存活时间>0才保留并绘制，否则自动销毁；

4\. 增加 `vy += 0.12` 模拟重力下落效果。



\## 三、新手常见踩坑解决方案

1\. \*\*按键按了没反应\*\*

&#x20;  原因：焦点在VSCode编辑器，窗口未激活；解决：鼠标点击黑色仿真窗口再按键。

2\. \*\*运行代码窗口一闪消失\*\*

&#x20;  解决：不要双击py文件运行，在VSCode终端/右上角运行按钮启动。

3\. \*\*字体报错 SysFont simhei 异常\*\*

&#x20;  解决：全部替换为 `pygame.font.Font(None, 字号)` 内置默认字体，无需读取系统字体。

4\. \*\*pip提示找不到pygame\*\*

&#x20;  解决：右下角切换当前Python解释器，重新执行 `pip install pygame`。

5\. \*\*图形旋转方向和预期相反\*\*

&#x20;  解决：修改角度加减符号 `now\_angle +=` / `now\_angle -=`；修改极坐标sin前正负号。



\## 四、新手拓展修改练习（基于本项目上手实操）

1\. 基础修改：修改 `gray\_len`、`red\_len` 数值，观察杆件长短变化；

2\. 交互修改：新增 `X` 按键，实现窗口手动加速旋转；

3\. 画面修改：修改RGB颜色三元组，更换导轨、杆件、文字颜色；

4\. 进阶拓展：增加半透明蓝色填充，实时画出闭合回路区域；

5\. 物理拓展：替换像素面积公式，改用三角函数计算真实物理几何面积，单位改为m²。



\## 五、开源说明

本项目仅用于高中物理可视化教学、Pygame新手入门学习，完全开源免费，可自由修改、分发，无需授权。

