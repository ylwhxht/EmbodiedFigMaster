# 可选的排图工具

Python 3 在调用目录写新文件，示例从环境变量或参数取当前技能路径。Pillow 用于字体宽度测量，不画位图。没有 Pillow 仍能出图，需实际查看宽度。默认主字体为 Arial。用 Fig 的 font 参数按图选择 Arial、Times New Roman 或 Comic Sans MS。可用 PEN_FAMILY、PEN_REGULAR、PEN_BOLD 指定默认字体及其常规、粗体文件。使用自定义字体时确认渲染设备也已安装。

```python
from pathlib import Path
import sys
sys.path.insert(0,str(Path(sys.argv[1])/'scripts'))
from pen import *
# 同一条路线。近处的山脊挡住了远处的目标，升高观察点后视线越过山脊。
f=Fig(1800,418,'Why does the target become visible?',font='Arial')
for x,high in [(0,False),(910,True)]:
    with f.group('above-ridge' if high else 'behind-ridge'):
        f.t(x+445,42,'A higher viewpoint clears the ridge' if high else 'The ridge blocks the view',35,K,True)
        f.path(f'M{x+55} 342 H{x+255} L{x+420} 204 L{x+604} 342 H{x+836}',D,3,fill=FOG)
        f.line([(x+755,342),(x+755,251)],K,4)
        f.path(f'M{x+755} 246 v-44 l58 22 Z',B,2,fill=B)
        f.t(x+772,382,'Target',30)
        y=109 if high else 286
        f.dot(x+91,y,15,K)
        if high:
            f.arrow([(x+109,112),(x+746,223)],T,4)
        else:
            # Intersection of the ray with the near slope.
            t=(342-286+(255-91)*138/165)/(664*138/165-62)
            hit=(x+91+t*664,286-t*62)
            f.line([(x+91,y),hit],K,4)
            f.line([hit,(x+750,224)],D,2,'7 7')
            f.dot(*hit,7,O)
        f.t(x+109,382,'Viewpoint',30)
f.save('result.svg')
```

同一 Fig 的普通文字、标题签、编号和测宽共享主字体。只有刻意区分原文指令或代码时才在 t 上用 `role="prompt"` 或 `role="code"`。需要自行测宽时传 `width(text, font=f.font)`。默认框边偏灰且无投影。`stroke=None` 可去掉框边，tab 的 stroke 和文字颜色分别指定。

查看 scripts/pen.py 的签名。坐标从左上起，t 的 y 是文字中心而非基线，a 可取 l/m/r，limit 是最大宽。eq 使用 _{i}、^{t} 和 Unicode。rect 的第 5 参数为填充，第 6 为轮廓。card 的第 5 参数是轮廓，第 6 为填充。line 和 arrow 接收点列。img('art/photo.png',x,y,w,h,16,B) 圆角满铺照片，img('art/object.png',x,y,w,h) 保持比例。传入项目内的独立文件。仅在显式指定 METHOD_FIGURE_ASSETS 后才能以简名在该目录查找。node 放圆节点，badge 放角标。path 可做斜面、扇形、轮廓或花括号。bar 可做连续或分段条。用 group 为对象命名并组合。颜色常量见文件首行。

使用 node(..., crop=True) 把照片裁成圆形。透明物件用默认的完整放置。把两端用于交代场景的大图分别放在 `with f.group('input-scene', role='context'):` 等组中。在关键处重用同一素材时保留该处的独立实例。已有补充数据可分组标记 `score`、`table`、`calculation` 或 `formula`。旧接口 `formula=True` 仍可用。两类检查层勿互相嵌套。把对象、动作、数据流和判断依据留在组外。

调用 `eq` 排版标识或维度时不会自动隐藏它们。PEN_MATH_FAMILY 设置公式字体族，PEN_MATH 指定对应字体文件。脚本不嵌入字体。检查版面时参考 [SVG 预检](svg-check.md)。
