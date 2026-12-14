# V3 写实工程

## 运行环境

使用 Apple Silicon Mac、Python 3.12、Xcode Command Line Tools、系统宋体以及带 libx264 的 FFmpeg。SKILL 指当前 Skill 的绝对路径。先激活虚拟环境并安装根目录的 requirements.txt。FFmpeg 不在 PATH 里时，给 build.sh 设置环境变量 FFMPEG，或给 shot.py 传 --ffmpeg。

```sh
python "$SKILL/scripts/start.py" film
cd film
bash build.sh sample
```

两条片尾分别输出 1920×1080、50 fps、204 帧，含 48 kHz 立体声合成配乐。程序自动编译本地 Metal 桥，检查视频能否完整解码，并把检查结果放入 qa。已有同名输出时应先另存。渲染中断时检查 .partial.mp4 文件。

## 复用为新工程

| 文件 | 修改内容 |
| --- | --- |
| [film.py](../assets/v3/src/film.py) | cuts 为 25 fps 时间基准的边界表。labels 和 apices 对应每镜的字幕与弧顶纵坐标。draw 控制视差、滚转、画幅和拍摄时间。 |
| [z.py](../assets/v3/src/z.py) | 读取单张底图，兼容 V3 原工程上下两幅的微距纹理布局。可选的 depths 函数依赖用户另备的 Depth Anything V2 代码、模型和 PyTorch 环境。 |
| [render.mm](../assets/v3/src/render.mm) | 建立 Metal 设备、纹理、网格和帧缓冲区。 |
| [lens.metal](../assets/v3/src/lens.metal) | project 负责深度投影和运动。expose 负责材质、灯光和影调。m 和 i 分别指版本和零起始镜头号。 |
| [score.py](../assets/v3/src/score.py) | 合成两个音色版本。重排时须同步改 cuts、音符、段落与终点，也可在项目根目录自备同长度 PCM WAV。 |
| [export.py](../assets/v3/src/export.py) | 将每个 25 fps 时间单位采样两次，送到 FFmpeg 编码，并核对音频时长。 |
| [audit.py](../assets/v3/src/audit.py) | 解码后按镜头对照切点、重复帧和局部变化。 |

每个版本有 38 镜。m 为 0 对应北京，1 对应融水。i 从 0 到 37，片尾索引为 37。每镜可直接提供 `plates/{m}_{i}.png` 和 `z/{m}_{i}.png`。单张底图优先于原工程命名，如 `plates/0_37.png` 会覆盖 `plates/b37.png` 的读取顺序。换图时必须更换对应深度图，并重标弧顶、动作范围和光照。单通道深度优先选用 16 位 PNG，近白远黑。不得用拼贴缩略图替代原图。

发行包仅提供末镜两组素材。另备齐相应版本的底图和逆深度图后，使用 `bash build.sh beijing` 或 `bash build.sh rongshui`。两套素材齐全时运行 `bash build.sh both`。完整时间表为 20.08 秒，1004 帧。默认配乐为合成音色。若自备配乐，整片用 北京.wav、融水.wav，片尾用 北京·片尾.wav、融水·片尾.wav。

## 用参考片找候选切点

```sh
python "$SKILL/scripts/cuts.py" reference.mp4 --output reference.json
```

该脚本比较恒定帧率视频的缩略图色差，输出原帧号、秒数和换算到 25 fps 的切点。结果含起点与结束边界。快速扫动和闪光可能误报，叠化可能漏报。用 --floor 和 --ratio 调节阈值。可变帧率先按实际时间戳转换。逐镜复核后再改镜头表。若切点舍入后重合，应提高时间精度。

## 解读检查结果

检查 missed_cuts 和 duplicate_transitions。local_change_pct 在下半幅跟踪特征并消除全局平移、旋转、缩放后，统计灰度差值超过 12 的像素比例。结合 matches 检查跟踪可靠性。水滴可能只涉及很小的区域，灯光变化也能抬高指标。edge_p99_1080 是统一到 1080p 后的前景边缘对比度参考。两者都无法证明原片分辨率或真实感。
