# 剪辑与封装

`BA041_Edit.blend` 是 Blender 5.2.3 LTS 的视频剪辑工程。保留项目的目录层级后打开，按 Home 查看完整时间线。通道 2 排列四段图像序列，通道 1 从第 1 帧起铺设 48 kHz 立体声混音。画面在 121、241、289 帧直接切换，没有叠化、变速或补帧。

渲染图已带有主场景的 AgX 显示变换。剪辑工程以 sRGB 读图并使用 Standard 显示，避免重复应用 AgX。工程内的备用 H.264 导出预设写入 `07_output/BA041_Alternate` 前缀，便于单独回看修改结果。

交付 MP4 由 `assemble.py` 按同一剪辑点直接顺序读取 16 位 PNG，并合入 PCM 音频。FFmpeg 执行 RGB 转 BT.709 有限范围 YUV、H.264 编码、AAC 编码及 MP4 封装。成片未添加字幕、商标、外购素材或额外合成层。

## 在项目根目录重做封装

需要 Python 3、FFmpeg 和 ffprobe。输出目录请使用新路径。脚本会拒绝覆盖已有成片，并检测时长、帧率、尺寸、音频和帧数。

```
python 05_edit/assemble.py --output ../BA041_new
```

只做成片时加 `--only master`。只做某镜小样时使用相应场景名，例如 `--only 03_Lock`。

## 从现有图像重建剪辑时间线

运行下面的命令会另存一个新的剪辑工程。重建脚本与封装脚本均按本次硬切方案工作。若改变镜头顺序、声音或时长，可直接在剪辑工程中导出修改版，也可同步改写脚本。

```
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P 05_edit/make_edit.py -- 05_edit/BA041_Rebuilt.blend
```
