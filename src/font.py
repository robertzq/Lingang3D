from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools import subset
import string
root=Path(__file__).resolve().parents[1]/'godot'
txt=''.join(p.read_text(encoding='utf8') for p in root.rglob('*.gd'))+string.printable+'©·“”—。…、！（）《》²'
for name,weight in [('Atlas',450),('AtlasBold',680)]:
 font=TTFont('C:/Windows/Fonts/NotoSansSC-VF.ttf')
 o=subset.Options()
 o.layout_features=[]
 sub=subset.Subsetter(options=o)
 sub.populate(text=txt)
 sub.subset(font)
 instantiateVariableFont(font,{'wght':weight},inplace=True)
 font.save(root/'art'/(name+'.ttf'))

