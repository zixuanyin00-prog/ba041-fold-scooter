# 折 · 启　/　BA-041 快速审阅

**电动滑板车商业广告　·　18 秒　·　1920 × 1080　·　24 fps**

[播放或下载成片](07_output/BA041_Fold_Release.mp4)　　[下载四镜主工程](01_project/BA041.blend)　　[连续观察动作](08_preview/inspection/BA041_OneTake.mp4)

[![四行依次为折叠、展开、锁定和驶出。三列依次为首帧、中帧和尾帧。](08_preview/ContactSheet.jpg)](08_preview/ContactSheet.jpg)

这个小包从[正式交付版本](https://github.com/zixuanyin00-prog/ba041-fold-scooter/tree/a10858e8f152ce6e5229a62198c3e04a42e578aa)取出 25 个原文件，方便在下载完整图像序列前看样。成片、三维主工程、制作源代码和对照图均保持原始字节。主工程在 Blender 5.2.3 LTS 中可单独打开，四个场景的模型、材质、灯光和动画均在文件内。看样无需运行脚本。

| 观看位置 | 核验内容 |
| --- | --- |
| 00:00–00:05 | 橙色拨扣释放，立管后折 75°，把手停在后轮上方 |
| 00:05–00:10 | 立管回到直立位置 |
| 00:10–00:12 | 插销归位，指示灯转绿 |
| 00:12–00:18 | 两轮随行程转动，车体向右出画，留半秒空景 |

- [控制骨骼和相机](01_project/README.md)　·　[模型与材质制作代码](02_assets/README.md)　·　[分镜表](shotlist.csv)　·　[运动数据](03_cache/motion.csv)
- [首版动态小样](08_preview/BA041_Review_v1.mp4)　·　[两版对照](08_preview/Versions.jpg)　·　[同帧复渲对照](08_preview/Rerender.jpg)
- [三维工程检查](08_preview/checks/scene.txt)　·　[完整版剪辑检查](08_preview/checks/timeline.txt)　·　[权属及授权](RIGHTS.md)　·　[第三方素材清单](third_party_bom.csv)

## 取得完整版

[原始版本的完整目录](https://github.com/zixuanyin00-prog/ba041-fold-scooter/tree/a10858e8f152ce6e5229a62198c3e04a42e578aa)含 432 张 16 位原图、剪辑工程、独立 WAV、逐镜小样和全部复验文件，约 2.62 GB。正式版本标识为 `a10858e8f152ce6e5229a62198c3e04a42e578aa`。本小包中的[完整清单副本](index/manifest.json)列的是正式版的 494 个文件，清单自身另计。

需要断点续传时，可用随附的 [get_full.py](get_full.py)。它只用 Python 3.10 及以上版本的标准库。先解压整个小包，在含有本文的目录打开终端。第一条命令仅在本地按 SHA-256 核对审阅文件。第二条命令才联网，从固定的 GitHub 版本取回缺少的文件，输出到同一目录下的 `BA041_Full`。建议另留 3 GB 可用空间。

```
python -X utf8 get_full.py
python -X utf8 get_full.py --download
```

网络中断后可再执行第二条命令。已经校验一致的文件会跳过，遇到内容不一致的现有文件会停下，不覆盖文件。取件脚本不会运行下载的代码。下载结束后打开 `BA041_Full/README.md` 即可查看正式版的完整索引。

## 离线抽看六帧

本机已安装 Blender 5.2.3 LTS 且终端能找到 `blender` 时，可在快速审阅目录执行下方命令。它使用小包内的三维工程，在离线模式下用 CPU 渲染六张低采样检查图。请将输出目录设为新的空目录。

```
blender -b --factory-startup --offline-mode --disable-autoexec -t 4 01_project/BA041.blend --python-exit-code 1 -P 02_assets/source/render.py -- --frames 1,120,240,280,400,432 --device CPU --percent 25 --spp 2 --out ../BA041_six
```

Railframe-Studio　·　BA041-FINAL-01　·　审阅资料不另计费
