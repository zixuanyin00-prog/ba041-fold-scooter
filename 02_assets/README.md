# 造型与材质

全部生产资源都在 `01_project/BA041.blend` 内。打开与渲染此文件不读取该目录中的代码。产品无外部模型、图片纹理、HDRI、链接库、字体或收费插件依赖。

## 制作源文件

| 文件 | 用途 |
| --- | --- |
| `source/parts.py` | 基础网格、剖面旋转、圆角、曲线和装配辅助 |
| `source/product.py` | 轮组、前叉、刹车、底盘、踏板、锁扣、立管、线缆及把手 |
| `source/finish.py` | 程序材质、粗糙度、微小凹凸和发光 |
| `source/motion.py` | 六骨骼、刚性连接、行程函数与锁灯时序 |
| `source/studio.py` | 无缝棚、轨道标线、灯光、相机轨迹与焦距 |
| `source/build.py` | 将各部件和镜头组装成共享对象的四场景工程 |
| `source/render.py` | 按全局帧号选择场景并渲染，可指定 CPU |

最终场景内有 19 个使用中的材质。哑光珍珠白框架配深色把套与轮胎，铝合金的切削面和反光橙安全件帮助辨认机械运动。车轮使用独立胎块和连续中央胎脊。光照来自棚内灯具和环境底色。

## 可选重建

在项目根目录运行以下命令可以在项目外另建一个模型副本。Blender 需在命令搜索路径内，或将命令中的 blender 换为它的完整可执行路径。

```
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P 02_assets/source/build.py -- --dst ../BA041_Rebuild/01_project/BA041.blend
```

该命令从空场景构建。手工改动已交付的工程后，修改内容不会自动反写到制作脚本。
