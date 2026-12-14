# Arc Motion · 弧光

**写实弧形匹配剪辑，运行在 Apple Silicon Mac 上的 Codex Skill。**

北京，茶滴落进茉莉花茶。广西融水，灯火映在苗寨前的水面。下面是用仓库里的两组素材和 V3 渲染器做出的片尾。

![左侧是茶滴溅起的涟漪，右侧是渐亮的苗寨和流动的水面倒影](references/v3.webp)

两条样镜都长 4.08 秒。上图为缩小的循环预览。本机输出各 204 帧，1920×1080、50 fps，带立体声配乐。

## 怎么做的

1. **匹配轮廓**　先从参考视频提取候选切点，标出每镜的弧顶。让山脊、瓦当、银饰或茶盏的轮廓在切镜时对齐。
2. **保留摄影纹理**　把高清底图和逆深度图映射到 512 × 288 格的网格上。移动虚拟相机时，前景和背景产生不同的位移。
3. **分别计算材质运动**　北京片尾计算落滴、液面波形、反射和折射。融水片尾分别处理雾、灯火和水面倒影。字幕在镜头渲染后绘制。
4. **检查成片**　解码视频，核对切点、重复帧和帧数。扣除全局运镜后再看前景变化，找出需要回看的镜头。

样镜的底图是 AI 生成的写实图像，原始尺寸为 1672 × 941。深度由 Depth Anything V2 Small 在本地估算。水滴、光影、相机移动和声音为程序模拟。单幅图无法恢复被挡住的表面，适合小幅运镜。

## 安装和试跑

准备 Apple Silicon Mac、Python 3.12、Xcode Command Line Tools、macOS 宋体和带 libx264 的 FFmpeg。以下命令从当前工作目录创建新项目。已有同名 Skill 时请先保留本地修改。

```sh
export SKILL="$HOME/.codex/skills/arc-motion"
git clone https://github.com/benphant/arc-motion.git "$SKILL"
python3.12 -m venv "$SKILL/.venv"
source "$SKILL/.venv/bin/activate"
python -m pip install -r "$SKILL/requirements.txt"

python "$SKILL/scripts/start.py" arc-demo
bash arc-demo/build.sh sample
```

输出为 `arc-demo/北京·片尾.mp4` 和 `arc-demo/融水苗族自治县·片尾.mp4`，检查报告位于 `arc-demo/qa/`。FFmpeg 不在 PATH 里时，最后一行改用 `FFMPEG=/path/to/ffmpeg bash arc-demo/build.sh sample`。装好依赖即可离线运行，无需另下模型或消耗视频生成积分。

新开 Codex 会话后可以直接试这句话。

> 用 $arc-motion 渲染北京茶盏和融水苗寨的写实样镜。逐帧检查落滴和倒影，再用我提供的参考片列一份弧形匹配剪辑表。

## 换自己的素材

在激活虚拟环境的终端运行。输入一张 16∶9 图片和同尺寸单通道逆深度图，近白远黑。先用 `plain` 检查视差，再按实际构图选用预设。

```sh
python "$SKILL/scripts/shot.py" source.png depth.png test.mp4 --profile plain --seconds 3 --width 1920
python "$SKILL/scripts/cuts.py" reference.mp4 --output cuts.json
```

[11 种材质和镜头预设](references/lens.md) · [V3 源码、配乐与验证说明](references/render.md) · [Codex 制作流程](SKILL.md)

仓库保留北京和融水两条片的 38 镜时间表、37 个切点、合成配乐代码、Metal 渲染器和逐镜检查工具。**公开素材仅限北京茶盏与融水苗寨两组片尾**，包括两张底图、两张 16 位逆深度图和上方预览。完整影片需要另备其余镜头的素材。
