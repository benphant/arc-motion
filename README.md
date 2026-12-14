# Arc Motion · 弧光

让长城的山脊、一道琉璃瓦和一只茶盏的杯沿，在切镜时接成同一条弧线。

Arc Motion 是一个给 Codex 用的本地视频制作 Skill。它能从参考片提取硬切位置，用高清底图与深度图做运动镜头，也能从几何图形逐帧绘制动画。渲染器使用 Apple Silicon 上的 Metal。三个脚本都能直接从命令行运行。

| 你想做的事 | 入口 | 结果 |
| --- | --- | --- |
| 按参考片的节奏规划镜头 | [cuts.py](scripts/cuts.py) | 候选切点的帧号、秒数、25 fps 时间表 |
| 让静帧里的物体和材质动起来 | [shot.py](scripts/shot.py) | 16∶9、50 fps 的无声单镜头 |
| 从零绘制动画，再检查每一镜 | [start.py](scripts/start.py) | 可修改的六镜工程、渲染器和检查脚本 |

## 安装

使用 Apple Silicon Mac、Python 3.12、Xcode Command Line Tools 和带 libx264 的 FFmpeg。将 `ffmpeg` 放进 PATH，或在渲染命令中加上 `--ffmpeg /path/to/ffmpeg`。几何示例使用 macOS 宋体。

```sh
export SKILL="$HOME/.codex/skills/arc-motion"
git clone https://github.com/benphant/arc-motion.git "$SKILL"
python3.12 -m venv "$SKILL/.venv"
source "$SKILL/.venv/bin/activate"
python -m pip install -r "$SKILL/requirements.txt"
```

已有同名技能时请先保留本地修改。安装后新开一个 Codex 会话，在项目目录里试试下面这条指令。

> 用 $arc-motion 读取 reference.mp4，列出切点和每镜时长。以茶盏的杯沿为匹配弧线，用 source.png 和 depth.png 渲染 3 秒样镜。检查水滴落点、杯沿变形和画面露边。全程本地运行。

## 用一张图做写实样镜

准备同尺寸的 16∶9 图片和单通道逆深度图。深度图近处白、远处黑，推荐 16 位 PNG。可用相机深度或自行运行 [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2) 生成。仓库不含模型权重、项目底图、音乐或成片。

```sh
python "$SKILL/scripts/shot.py" source.png depth.png plain.mp4 --profile plain --seconds 3 --width 1920
```

先看基础视差，再针对构图选材质。比如 `teacup` 会让一滴水在约 1.26 秒时落在画面水平正中、距顶 75% 的位置。只有这里落在茶面上时，才能直接使用下面的命令。

```sh
python "$SKILL/scripts/shot.py" source.png depth.png tea.mp4 --profile teacup --seconds 3 --width 1920
```

[11 个预设的构图条件和调参方法](references/lens.md)涵盖金属、银饰、蒸汽、水面、村寨灯火等。单张照片看不到被遮挡的背面。发现边缘拉伸时先减小 `--slide`，再检查深度图。脚本在本机编译、渲染和编码，无需云端视频生成服务。

## 不准备素材也能试跑

在新的工作目录中运行以下命令。它会绘制一段 5 秒的几何动画，检查镜头内的局部变化，再从导出文件重新检测切点。

```sh
python "$SKILL/scripts/start.py" demo
python demo/render.py --width 960 --mult 1 demo.mp4
python demo/audit.py demo.mp4 --json audit.json
python "$SKILL/scripts/cuts.py" demo.mp4 --output cuts.json
```

![几何模板的六个镜头，依次为山岚、折扇、银蝶、雨声、飞瀑和灯火](references/demo.jpg)

示例共 125 帧，预期在第 25、41、54、66、76 帧切镜。输出中的 0 和 125 是起点和结束边界。修改 `demo/program.py` 可以换镜头、调顺序和改时长。

换成自己的恒定帧率参考片时，将最后一条命令中的 `demo.mp4` 改成片源路径。闪光、快速运动和叠化会影响检测，卡音乐时还需要对照音轨复核。详见[工程模板与检查方法](references/render.md)和 [Skill 工作流程](SKILL.md)。
