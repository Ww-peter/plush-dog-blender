# plush-dog-blender 🐶

用一段 Blender Python 脚本，生成一只趴着的毛绒小狗：奶油色身体、棕色长耳朵、大大的椭圆形棕色鼻子、小豆豆眼，躺在蓝灰色毯子上。

这个项目源于一张真实毛绒玩具的照片——把照片里的形象用代码在 Blender 里重新捏出来。

## 效果

运行脚本后会用 Cycles 渲染出 1000×1000 的图片，并保存 `.blend` 工程文件到 `output/` 文件夹。

## 使用方法

需要 Blender 4.x / 5.x（在 5.3.1 上测试通过）。

**方法一：Blender 界面里运行**

1. 打开 Blender，切换到「脚本」(Scripting) 工作区
2. 打开 `plush_dog.py`，点击运行脚本

**方法二：命令行运行**

```bash
blender --background --python plush_dog.py
```

## 它是怎么做的

- 身体、头、口鼻、耳朵、腿、尾巴全部由缩放过的球体（椭球）拼成，天然有毛绒玩具的圆润感
- 材质用 Principled BSDF + 噪点凹凸（Noise → Bump）模拟绒毛质感
- 材质颜色按线性色彩空间调过，避免渲染发白
- 灯光：一盏太阳光 + 一盏面光源，世界背景为浅灰

想改胖瘦：调整脚本里各部件 `scale` 的 z 值即可（数值越大越厚实）。

## License

MIT
