# 渲染与复查

需要 macOS、Metal GPU、clang++、FFmpeg、宋体和 Python。优先用现成的本地工具链。本机测试环境为 Python 3.12、skia-python 144.1、NumPy、Pillow、opencv-python-headless。其他平台需要改写 Metal 和字体部分，绘制函数与时间表可保留。下方变量 SKILL 指技能根目录，FFMPEG 指可执行文件绝对路径。

```sh
python "$SKILL/scripts/start.py" film
cd film
python render.py --ffmpeg "$FFMPEG" --width 960 --mult 1 draft.mp4
python audit.py draft.mp4 --json draft.json
```

默认示例长五秒，无声，六镜。编写自己的 program.py。传入 16 位 PCM WAV 时，长度应与时间线相同。当前模板要求画面为 16∶9，宽度是 32 的倍数，以 25 帧为时间基准，输出帧率等于 25 乘 mult。其他时间基准须同步修改 render.py、program.py、audit.py 中的换算。重新编译时在工程中运行以下第一条命令。

```sh
clang++ -O3 -fobjc-arc -framework Foundation -framework Metal -dynamiclib glaze.mm -o glaze.dylib
python render.py --ffmpeg "$FFMPEG" --width 3840 --mult 2 --audio score.wav master.mp4
python audit.py master.mp4 --json audit.json
"$FFMPEG" -v error -xerror -i master.mp4 -f null -
```

- studio.py 把逻辑原点放在画面中心，横向范围 ±960，纵向 ±540。曲线 path 接受二元端点、四元二次曲线和六元三次曲线。通过 local 和 clip 控制局部坐标与遮挡。arc 返回弧线纵坐标，band 绘制等高弧带。不要直接导入尚未初始化的全局画布。需要直接操作时使用 `import studio as s` 后访问 `s.C`。
- scenes.py 是可选的绘制函数库。可从 wall 的分层投影、terraces 的水纹、ornament 的垂饰、music 的琴弓、village 的夜景中提取结构。不同地点要重写地标和动作，避免只改标签。大部分函数取归一化镜内时间 u。含第二个参数的函数用 lambda 绑定变体。
- program.py 的 sequence 返回逐镜表，cuts 必须严格递增且比镜头多一项。draw 每帧先完整覆盖画布，再调用 finish 完成着色并取得共享 BGRA 缓冲区。caption 最后在该缓冲区原位绘制文字。保存跨帧结果需复制数组。render.py 直接向 FFmpeg 输送原帧。输出目标应为新文件。
- audit.py 只读取已解码视频。用低分辨率帧差峰值检查候选切点。读取 local_change_pct 时，先确认前景位于默认裁切范围。该指标将画面缩至 640×360，在下半幅跟踪特征、拟合全局平移旋转缩放，统计灰度残差大于 12 的像素占比。结果很低时回看主体和动作分解，跟踪失败时结合 matches 判断。光照、噪点和遮挡也能影响结果。edge_p99_1080 是统一至 1080p 后前景边缘梯度的第 99 百分位，只能提示边缘对比度，不能证明分辨率或真实细节。不要把这些指标当作画质评分。

## 参考片切点

```sh
python "$SKILL/scripts/cuts.py" reference.mp4 --output reference.json
```

此命令用缩略图色差和局部峰值检测恒定帧率的硬切，返回原始帧号、秒和换算到 25 fps 的候选表。先确认首帧、片尾及最快连续切点。快速扫动和闪光会误报，低对比度或叠化会漏报。可通过 --floor 与 --ratio 调整阈值。可变帧率应先按时间戳对齐，不能用平均帧率推算。若换算后有重合切点，改用更精细时间基准。逐镜审片时同时核查旋律和打击音，不要把所有视觉切点都认作音符起点。
