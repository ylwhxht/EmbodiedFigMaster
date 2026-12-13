# 可选的排图工具

Python 3 在调用目录写新文件，示例从环境变量或参数取当前技能路径。Pillow 用于字体宽度测量，不画位图。没有 Pillow 仍能出图，需实际查看宽度。Windows 自带 Comic Sans MS 时可直接调用。其他环境用 PEN_FAMILY、PEN_REGULAR 和 PEN_BOLD 指定可用字体族及相应 ttf 文件。

```python
from pathlib import Path
import sys
sys.path.insert(0,str(Path(sys.argv[1])/'scripts'))
from pen import *
f=Fig(1800,800,'Task name')
with f.group('sample'):
    f.img(Path(sys.argv[2]),20,50,135,165)  # 本项目新制作的独立对象
    f.arrow([(170,120),(240,120)],O)
    f.card(250,50,415,170,B,ICE)
    f.tab(458,50,'Observation')
    f.t(458,121,'A short question',31,K,True)
    f.eq(458,174,'Δ_{i} = 0',32)
f.save('result.svg')
```

查看 scripts/pen.py 的签名。坐标从左上起，t 的 y 是文字中心而非基线，a 可取 l/m/r，limit 是最大宽。eq 使用 _{i}、^{t} 和 Unicode。rect 的第 5 参数为填充，第 6 为轮廓。card 的第 5 参数是轮廓，第 6 为填充。line 和 arrow 接收点列。img('art/photo.png',x,y,w,h,16,B) 圆角满铺照片，img('art/object.png',x,y,w,h) 保持比例。传入项目内的独立文件。仅在显式指定 METHOD_FIGURE_ASSETS 后才能以简名在该目录查找。node 放圆节点，badge 放角标。path 可做斜面、扇形、轮廓或花括号。bar 可做连续或分段条。用 group 为对象命名并组合。颜色常量见文件首行。

使用 node(..., crop=True) 把照片裁成圆形。透明物件用默认的完整放置。PEN_MATH_FAMILY 设置公式字体族，PEN_MATH 指定对应字体文件。指定的字体需要在渲染设备可用。脚本不嵌入字体。检查版面时参考 [SVG 预检](svg-check.md)。
