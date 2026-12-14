# 摄影材质与深度镜头

先用开场、最短微距镜头和长片尾各做一次动态测试。保留实际纹理和材质瑕疵。避免一张小图裁出多个低清镜头，也不要把放大的编码文件称作原生高清素材。帧率增加必须伴随时间重新采样。

## 搭建样镜

准备一张 16∶9 的原图和对应尺寸的单通道 PNG 逆深度图，近白远黑，推荐 16 位。可用相机深度，或本地 [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2) 的 Small 模型估算相对深度。估算结果无法恢复物体背面，避免大角度环绕和明显穿帮。查看细弦、发丝、透明物体，必要时按结构单独指定深度。

Apple Silicon Mac 需要 clang++、Metal、Python、OpenCV、NumPy 和含 libx264 的 FFmpeg。SKILL 代表本技能目录。以下命令编译一个临时 Metal 渲染器，不访问网络，不申请积分。

```sh
python "$SKILL/scripts/shot.py" source.png depth.png shot.mp4 --profile metal --seconds 1.2 --slide 0.12 --width 1920 --ffmpeg "$FFMPEG"
```

脚本使用 512×288 个网格单元，按相对深度反投影，再将曲面投到运动相机上。每帧计算材质和光照，输出 50 fps 无声样镜。slide 的范围为 −0.18 至 0.18。plain 用于基础测试，metal 和 silver 为金属，foliage 和 cloth 适合叶片与织物，steam 适合蒸汽，valley 适合远山薄雾。waterfall 假设水流从画面中线向下，river 假设下半部为水面。village 假设灯火位于中下部且河面在底部约 20%。teacup 假设茶面从画面中线开始，在 1.255 秒时有水滴落到水平正中、距顶约 75% 处。此类预设只适合构图匹配的素材。切勿将特效覆盖到无关区域。

## 扩展到正片

将 [镜头着色器](../assets/lens/lens.metal) 和 [渲染桥](../assets/lens/render.mm) 复制到项目，按目标画面边界调整运动范围。先验证真实动作和遮挡，再叠静止的高分辨率字幕。检查首、中、尾帧与正常速度回放，避免局部拉丝、画面露边、光照抽动、烟雾倒流、水滴漂浮。避免在液体、玻璃或远山上直接套用深度估计而忽略表面反射、折射、对焦和空气透视。只有景深视差的镜头应如实标注。按需要配合 [剪辑与验证](render.md) 中的切点检测。多镜头项目共用一次 GPU 初始化，换镜时更新纹理和深度即可。
