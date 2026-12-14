from z import *
import ctypes as ct, subprocess as sp
from PIL import ImageFont, ImageDraw, Image
from functools import lru_cache
from math import *

cuts = [
    0,
    32,
    58,
    84,
    95,
    101,
    107,
    120,
    135,
    148,
    162,
    177,
    190,
    204,
    219,
    227,
    237,
    245,
    256,
    268,
    276,
    286,
    294,
    302,
    313,
    320,
    326,
    334,
    342,
    349,
    357,
    363,
    370,
    377,
    384,
    390,
    395,
    400,
    502,
]
labels = [
    "万里长城 琉璃瓦 宫门 铜狮 彩画 景泰蓝 青花瓷 雕漆 凤冠 京剧脸谱 折扇 宫灯 铜锣 京鼓 快板 二胡 竹编 冰糖葫芦 北京烤鸭 荷叶饼 芝麻烧饼 炸酱面 铜锅涮肉 豌豆黄 驴打滚 银杏 香山红叶 荷叶 荷花 胡同初雪 自行车 汉白玉 鸟巢 国贸 冰花 茉莉花茶 紫砂壶 北京".split(),
    "融水梯田 银冠 元宝山 飞瀑 竹叶 稻浪 高山茶 竹编 银蝶 银项圈 苗绣 蜡染 织锦 百褶裙 百鸟衣 芦笙 铜鼓 皮鼓 笙斗 紫黑香糯 五色糯米饭 竹筒饭 烤鱼 腊肉 辣椒 炒茶 炒米 打油茶 酒坛 糯米酒 融江 竹排 篝火 林海 风雨桥 银铃 吊脚楼 融水苗族自治县".split(),
]
# Position of visible crest in each actual image.
apices = [
    [
        0.539,
        0.477,
        0.105,
        0.446,
        0.128,
        0.118,
        0.113,
        0.078,
        0.444,
        0.452,
        0.084,
        0.009,
        0.125,
        0.127,
        0.119,
        0.42,
        0.115,
        0.09,
        0.11,
        0.123,
        0.127,
        0.15,
        0.13,
        0.089,
        0.12,
        0.124,
        0.068,
        0.11,
        0.077,
        0.06,
        0.125,
        0.12,
        0.17,
        0.175,
        0.196,
        0.22,
        0.06,
        0.378,
    ],
    [
        0.50,
        0.478,
        0.528,
        0.068,
        0.10,
        0.123,
        0.165,
        0.13,
        0.37,
        0.11,
        0.135,
        0.116,
        0.16,
        0.126,
        0.11,
        0.482,
        0.12,
        0.13,
        0.137,
        0.121,
        0.11,
        0.09,
        0.13,
        0.162,
        0.09,
        0.15,
        0.114,
        0.156,
        0.13,
        0.12,
        0.08,
        0.128,
        0.101,
        0.12,
        0.07,
        0.128,
        0.141,
        0.391,
    ],
]


def init(w):
    global gpu, b, H, W
    W = w
    H = w * 9 // 16
    b = np.empty((H, W, 4), np.uint8)
    gpu = ct.CDLL("./src/render.dylib")
    gpu.setup.argtypes = [ct.c_char_p, ct.c_int, ct.c_int]
    gpu.plate.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_int, ct.c_int]
    gpu.frame.argtypes = [ct.c_void_p, ct.c_void_p]
    if gpu.setup(Path("src/lens.metal").read_bytes(), W, H):
        raise RuntimeError("Metal pipeline initialization failed")


cv.setNumThreads(3)


def setshot(m, i):
    global full
    im = get(m, i)
    if im is None:
        raise FileNotFoundError(f"Add plates/{m}_{i}.png for {labels[m][i]}")
    h, w = im.shape[:2]
    full = h >= 680
    path = f"z/{m}_{i}.png"
    z = cv.imread(path, cv.IMREAD_UNCHANGED)
    if z is None or z.shape != (h, w) or z.dtype not in (np.uint8, np.uint16):
        raise ValueError(f"{path} must be a single-channel 8- or 16-bit image of size {w}x{h}")
    if z.min() == z.max():
        raise ValueError(f"{path} contains no depth variation")
    z = z.astype("float32") / float(np.iinfo(z.dtype).max)
    z = cv.GaussianBlur(z, (0, 0), 11 if full else 16)
    im = cv.cvtColor(im, cv.COLOR_BGR2BGRA)
    gpu.plate(im.ctypes.data, z.ctypes.data, w, h)


@lru_cache(256)
def letters(text, size, spacing):
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Songti.ttc", size, 1)
    a = Image.new("L", ((size + spacing) * len(text) + 40, size * 2))
    d = ImageDraw.Draw(a)
    for j, c in enumerate(text):
        d.text((20 + j * (size + spacing), 0), c, font=font, fill=255)
    return np.array(a.crop(a.getbbox()))[:, :, None] / np.float32(255.0)


def printlabel(m, i, u):
    end = i == 37
    strength = np.clip((u - 0.28) * 7.25, 0, 1) if end else 1.0
    if not strength:
        return
    a = (
        letters(
            labels[m][i],
            round(H * (0.073 if end else 0.048)),
            round(H * (0.012 if end else 0.0045)),
        )
        * strength
    )
    h, w = a.shape[:2]
    center = 0.406 if not end else (0.293 if m else 0.369)
    x = (W - w) // 2
    y = int(H * center - h / 2)
    target = b[y : y + h, x : x + w, :3]
    dark = (m == 0 and i in [0, 31]) or (m == 1 and i in [0, 2, 6, 33])
    fill = np.float32([26, 25, 27] if dark else [220, 240, 248])
    target[:] = target * (1 - a) + a * fill


def draw(m, i, u, label=True):
    dur = (cuts[i + 1] - cuts[i]) / 25
    apex = apices[m][i]
    zoom = 1.10 if full else 1.121
    if full:
        win = min(1.0, (1.0 - apex) / 0.497)
        if apex < 0.45:
            win = (1.0 - apex) / 0.498
    else:
        win = (1.0 - apex) / 0.493
    off = apex - win * 0.495
    if m and i == 37:
        win = 1.093
        off = -0.11
    if not m and i == 15:
        win = 1.0
        off = -0.041
    anim = 0.057 if not full else 0.019
    slide = 0.128 if full else 0.168
    if i == 0:
        anim = 0.012
        slide = 0.222
        zoom = 1.148
    if i == 37:
        anim = 0.003
        slide = 0.104 if m else 0.052
        zoom = 1.068
    if i == 15 and not m:
        anim = 0.016
    if not m and i in [10, 30, 9]:
        anim = 0.11
        zoom = 1.18
    ud = u - 0.25 * sin(2 * pi * u) / (2 * pi)
    params = np.float32(
        [
            m,
            i,
            dur * u,
            ud,
            dur,
            win,
            off,
            apex,
            W,
            H,
            zoom,
            anim,
            1 if (i % 3 == 0 or i % 3 == 2) else -1,
            0,
            slide,
            0,
        ]
    )
    gpu.frame(params.ctypes.data, b.ctypes.data)
    if label:
        printlabel(m, i, u)
    return b


def board(m):
    init(640)
    output = np.zeros((8 * 162, 5 * 288, 3), np.uint8)
    for i in range(38):
        setshot(m, i)
        im = draw(m, i, 0.5)
        y = i // 5 * 162
        x = i % 5 * 288
        output[y : y + 162, x : x + 288] = cv.resize(
            im[:, :, :3], (288, 162), interpolation=cv.INTER_AREA
        )
    cv.imwrite(f"qa/check{m}.jpg", output)


if __name__ == "__main__":
    for m in range(2):
        board(m)
