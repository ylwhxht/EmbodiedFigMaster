# 可选的排图工具

Python 3 在调用目录写新文件，示例从环境变量或参数取当前技能路径。Pillow 用于字体宽度测量，不画位图。没有 Pillow 仍能出图，需实际查看宽度。默认主字体为 Arial。用 Fig 的 font 参数按图选择 Arial、Times New Roman 或 Comic Sans MS。可用 PEN_FAMILY、PEN_REGULAR、PEN_BOLD 指定默认字体及其常规、粗体文件。使用自定义字体时确认渲染设备也已安装。

```python
from pathlib import Path
import sys
sys.path.insert(0,str(Path(sys.argv[1])/'scripts'))
from pen import *
# 同一批候选，保持顺序、编号和刻度，展示谁跨过了阈值。
f=Fig(1800,440,'Filter candidates before matching',font='Arial')
with f.group('cutoff'):
    f.t(350,51,'Keep scores of 0.6 or higher',36,K,True)
    candidates=[('A',0.8),('B',0.4),('C',0.7)]
    for i,(name,score) in enumerate(candidates):
        y=140+100*i
        c=T if score>=0.6 else D
        f.badge(85,y,name,c,27)
        f.bar(139,y-16,500,32,score,c)
        f.t(690,y,str(score),31,K)
    f.line([(439,92),(439,389)],K,3,'6 5')
    f.t(439,407,'0.6',28)
with f.group('next-step'):
    f.arrow([(771,232),(1055,232)],B)
    f.t(910,185,'Filter once',32,K,True)
    f.t(1420,130,'Compare the survivors',37,K,True)
    keep=[name for name,score in candidates if score>=0.6]
    for i,name in enumerate(keep):
        f.badge(1420+200*(i-(len(keep)-1)/2),231,name,T,46)
    f.t(1420,332,'B falls below the cutoff',30,K)
f.save('result.svg')
```

同一 Fig 的普通文字、标题签、编号和测宽共享主字体。只有刻意区分原文指令或代码时才在 t 上用 `role="prompt"` 或 `role="code"`。需要自行测宽时传 `width(text, font=f.font)`。默认框边偏灰且无投影。`stroke=None` 可去掉框边，tab 的 stroke 和文字颜色分别指定。

查看 scripts/pen.py 的签名。坐标从左上起，t 的 y 是文字中心而非基线，a 可取 l/m/r，limit 是最大宽。eq 使用 _{i}、^{t} 和 Unicode。rect 的第 5 参数为填充，第 6 为轮廓。card 的第 5 参数是轮廓，第 6 为填充。line 和 arrow 接收点列。img('art/photo.png',x,y,w,h,16,B) 圆角满铺照片，img('art/object.png',x,y,w,h) 保持比例。传入项目内的独立文件。仅在显式指定 METHOD_FIGURE_ASSETS 后才能以简名在该目录查找。node 放圆节点，badge 放角标。path 可做斜面、扇形、轮廓或花括号。bar 可做连续或分段条。用 group 为对象命名并组合。颜色常量见文件首行。

使用 node(..., crop=True) 把照片裁成圆形。透明物件用默认的完整放置。确需保留辅助算式时，用 `with f.group('score-rule', formula=True):` 单独包住算式及其底框。把对象、动作说明和流程连线留在组外。调用 `eq` 排版标识或维度时不会自动隐藏它们。PEN_MATH_FAMILY 设置公式字体族，PEN_MATH 指定对应字体文件。脚本不嵌入字体。检查版面时参考 [SVG 预检](svg-check.md)。
