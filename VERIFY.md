# BA-041 复验记录

本次在 Windows 11（10.0.26300）上制作。主工程和剪辑工程由 Blender 5.2.3 LTS 打开，渲染设备为 NVIDIA GeForce RTX 5060 Laptop GPU，使用 Cycles 和 OptiX。封装与读回使用 FFmpeg、ffprobe 9.0.2。媒体检查环境为 Python 3.12.10、NumPy 2.4.4、OpenCV 4.13.0、Pillow 13.0.0。重新合成机械声时还用到 SciPy 1.17.1。

核验方式是同机换路径、恢复出厂配置、关闭自动运行并重开工程。没有把这项检查当作另一台物理电脑或另一种操作系统上的测试。

## 1　先验完整性

在完整的项目根目录运行以下命令。只需 Python 3.10 或更新版本，不需登录、网络或额外 Python 包。脚本逐项检查文件长度、SHA-256、全局帧序、PNG 头、混音长度和预览索引。清单不自列，清单本身由订单所附版本标识与校验值定位。

```
python -X utf8 08_preview/checks/verify.py
```

## 2　重开源工程并检查动作

以下记录保留了实际运行时的相对路径。命令工作目录为项目根目录。为便于跨机器复用，以下将本机 Blender 可执行文件写作 `blender`。所有工作目录和输出目录均可改为新的空目录。

渲染前把 `01_project/BA041.blend` 单独复制到项目外的 `../../checks/MoveTest/01_project/`，副本旁不放制作脚本或媒体。用引擎出厂配置加载它，逐帧读取骨骼和相机，在内存中试改材质和焦距后恢复，没有保存回原工程。

```
blender -b --factory-startup --disable-autoexec -t 3 ../../checks/MoveTest/01_project/BA041.blend --python-exit-code 1 -P 08_preview/checks/check_scene.py -- ../../checks/MoveTest/03_cache
```

实际脚本输出见 [scene.txt](08_preview/checks/scene.txt)。数值表见 [motion.csv](03_cache/motion.csv)。记录包括设定帧段、活动相机、无外部媒体、折角、插销、指示灯、轮组接地和末段出画。测量口径见[动画数据说明](03_cache/README.md)。

## 3　同帧复渲

第一条命令渲染到第 408 帧后中断，第二条命令用同一工程和设置从第 409 帧接续。日志保留两段设备记录，累计时间从各次启动计算。第三条命令在新目录的工程上抽帧复渲。脚本会跳过已存在的大于 1 KB 的同名文件。要重做整片，请把第一条命令的输出目录改为新的空目录，正常跑完 432 帧后可跳过第二条。没有兼容的显卡时可以加 `--device CPU`。

```
blender -b --factory-startup --disable-autoexec -t 8 01_project/BA041.blend --python-exit-code 1 -P 02_assets/source/render.py -- --frames 1-432 --out 04_render
blender -b --factory-startup --disable-autoexec -t 8 01_project/BA041.blend --python-exit-code 1 -P 02_assets/source/render.py -- --frames 409-432 --out 04_render
blender -b --factory-startup --disable-autoexec -t 4 ../../checks/MoveTest/01_project/BA041.blend --python-exit-code 1 -P 02_assets/source/render.py -- --frames 60,180,264,360 --out ../../checks/MoveTest/04_render
```

抽帧命令生成的四张原图已按原名放入 [rerender](08_preview/rerender/)。[渲染日志](08_preview/checks/render.txt)保留设备和渲染脚本的逐帧原始记录，分别列出每帧运行耗时、这一轮的累计秒数及写入字节数。日志未包含 Blender 另行输出的本机绝对路径。复渲核对使用解码的 16 位通道值。采样、并行计算、去噪和硬件差异可能使两次渲染有少量像素差异。

## 4　重开剪辑时间线

使用 [make_edit.py](05_edit/make_edit.py) 从四段序列和 WAV 生成时间线。为防止目录信息随工程外发，交付前清除了文件浏览器保留的本机起始目录。交付剪辑工程另存为 `05_edit/BA041_Edit.blend`。

```
blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P 05_edit/make_edit.py -- 05_edit/BA041_Work.blend
```

把剪辑工程及其依赖按原结构单独复制到 `../../checks/MoveTest/timeline_copy/`，再运行下列检查。检查覆盖全部 432 张原图和 1 份音频，输出四镜首、中、尾共 12 张时间线读回图。实际脚本输出见 [timeline.txt](08_preview/checks/timeline.txt)。

```
blender -b --factory-startup --disable-autoexec -t 4 ../../checks/MoveTest/timeline_copy/05_edit/BA041_Edit.blend --python-exit-code 1 -P 08_preview/checks/check_edit.py -- ../../checks/MoveTest/vse
```

## 5　编码与核对

成片按顺序读取每一张 PNG，不经过中间有损视频。下列命令为制作时的调用。再运行时将 `--output .` 改为新的空目录，如 `--output ../BA041_new`。编码脚本不会覆盖已有成片。

```
python -u -X utf8 05_edit/assemble.py --output . --only 01_Fold
python -u -X utf8 05_edit/assemble.py --output . --only 02_Rise
python -u -X utf8 05_edit/assemble.py --output . --only 03_Lock
python -u -X utf8 05_edit/assemble.py --output . --only 04_Run
python -u -X utf8 05_edit/assemble.py --output . --only master
```

编码器参数与 ffprobe 原始输出分别记录在 [折叠](08_preview/checks/encode_01.txt)、[展开](08_preview/checks/encode_02.txt)、[回扣](08_preview/checks/encode_03.txt)、[驶出](08_preview/checks/encode_04.txt)和[成片](08_preview/checks/encode_master.txt)日志中。日志中 `.partial.mp4` 为探测期间的临时名。通过探测后原文件改为日志末行的正式名称，字节内容不变。

```
python -X utf8 08_preview/checks/sheets.py --output 08_preview
python -u -X utf8 08_preview/checks/check_media.py --timeline-dir ../../checks/MoveTest/vse --table 08_preview/checks/frames.csv
```

若只需无损核查现有文件，可省略联系表命令，单独运行 `python -X utf8 08_preview/checks/check_media.py`。不传 `--timeline-dir` 时跳过需上一步生成的 VSE 读回图。要检查全部对照，请按步骤 4 生成这 12 张图。

[实测输出](08_preview/checks/media.txt)同时记录逐帧 PNG 校验、视频解码、音轨相关系数、剪辑与渲染对照。MAE8 和 RMSE8 分别把 16 位绝对误差均值与均方根误差除以 257，方便按 8 位色阶理解。MAX16 是原始 16 位最大通道差。[逐帧对照表](08_preview/checks/frames.csv)含解码后 BGR 16 位小端像素的摘要和每一帧与成片之间的误差，区别于清单中整文件的散列值。

## 6　不切镜核验

检查摄影机在主工程副本上使用相同的 432 帧机构动作。相机轨迹、对焦距离和视角持续变化，画面没有硬切。可打开 [BA041_OneTake.blend](08_preview/inspection/BA041_OneTake.blend) 检查关键帧。该片仅为动作核验小样。

```
blender -b --factory-startup --disable-autoexec -t 5 08_preview/inspection/BA041_OneTake.blend --python-exit-code 1 -P 02_assets/source/render.py -- --frames 1-432 --percent 50 --spp 16 --out ../../scratch/continuity
```

[检查记录](08_preview/inspection/inspection.txt)来自生成该视角时对投影包围范围的测量。该角度采用同一套轮组、转轴和锁定动作，与四镜主片的构图和退出画面的帧号略有不同。

## 7　从剪辑工程另存修改版

**交付成片的音轨、画面和容器均为 18.000 秒。** 原剪辑直接按第 5 节重做封装即可。以下仅供在 Blender 中改动画面、保留原混音和原时长时使用。请在项目副本中操作。两个临时导出文件均由本节命令生成，不随包重复提供。

在第 4 节的移位副本上实测了 Blender 直接导出。备用预设生成 432 帧画面，AAC 音轨尾部多出 5 毫秒。将备用导出的视频流直接复制，声音改用工程内的 48 kHz 原混音封装，就能保留这 432 帧并使音视频时长对齐。若已修改声音或时长，应换成修改后的混音及对应时间。

在项目根目录启动备用导出，路径与第 4 节一致。

```
blender -b --factory-startup --disable-autoexec -t 4 ../../checks/MoveTest/timeline_copy/05_edit/BA041_Edit.blend --python-exit-code 1 -a
```

再将工作目录切换到该副本的根目录，即含有 `05_edit` 和 `06_audio` 的目录。实测命令与原始输出如下。

```
ffprobe -v error -count_frames -show_entries stream=codec_name,nb_read_frames,width,height,r_frame_rate,duration,sample_rate,channels:format=duration,size -of compact 07_output/BA041_Alternate0001-0432.mp4
stream|codec_name=h264|width=1920|height=1080|r_frame_rate=24/1|duration=18.000000|nb_read_frames=432
stream|codec_name=aac|sample_rate=48000|channels=2|r_frame_rate=0/0|duration=18.005000|nb_read_frames=844
format|duration=18.005000|size=8529112

ffmpeg -nostdin -n -v error -i 07_output/BA041_Alternate0001-0432.mp4 -i 06_audio/BA041_foley.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -b:a 256k -t 18 -movflags +faststart 07_output/BA041_Exact.mp4
ffprobe -v error -count_frames -show_entries stream=codec_name,nb_read_frames,width,height,r_frame_rate,duration,sample_rate,channels:format=duration,size -of compact 07_output/BA041_Exact.mp4
stream|codec_name=h264|width=1920|height=1080|r_frame_rate=24/1|duration=18.000000|nb_read_frames=432
stream|codec_name=aac|sample_rate=48000|channels=2|r_frame_rate=0/0|duration=18.000000|nb_read_frames=844
format|duration=18.000000|size=8529028
```

单独导出 WAV 时也建议按采样数核对。此片每声道为 864,000 个采样，已提供的 `06_audio/BA041_foley.wav` 可直接使用。实测 Blender 的默认独立混音导出给出 864,768 个采样。截取前 18 秒后，双声道的 24 位 PCM 数据与随包混音逐字节一致。
