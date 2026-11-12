from pathlib import Path
import hashlib,json,math
from PIL import Image,ImageDraw,ImageFont
from ArtAcceptanceState import accepted_unchanged
root=Path(__file__).resolve().parent.parent
data=json.loads((root/'assets/runtime-catalog.json').read_text(encoding='utf-8-sig'))
font_file=root/'assets/fonts/NotoSansCJKsc-Regular.otf'
font=ImageFont.truetype(str(font_file),22)
small=ImageFont.truetype(str(font_file),16)
assets=data['assets']; fish=[e for e in assets if e['category']=='fish']
scenes=[e for e in assets if e['category']=='scenes']
tile=192; cols=6; titleh=66; sceneh=132; top=titleh+sceneh*math.ceil(len(scenes)/3)
canvas=Image.new('RGB',(cols*tile,top+tile*math.ceil(len(fish)/cols)+48),(242,235,217));draw=ImageDraw.Draw(canvas)
draw.text((22,18),f'灵海仙渔 · {len(scenes)}处场景与{len(fish)}种静态鱼类',font=font,fill=(26,73,62))
for i,e in enumerate(scenes):
    im=Image.open(root/e['file']).convert('RGBA');im.thumbnail((cols*tile//3-10,sceneh-30),Image.Resampling.LANCZOS)
    x=(i%3)*(cols*tile//3)+5;y=titleh+(i//3)*sceneh
    canvas.paste(im,(x,y),im);draw.text((x,y+sceneh-27),e['name'],font=small,fill=(26,73,62))
for i,e in enumerate(fish):
    im=Image.open(root/e['file']).convert('RGBA');im.thumbnail((tile-20,tile-42),Image.Resampling.LANCZOS)
    x=(i%cols)*tile+(tile-im.width)//2;y=top+(i//cols)*tile+(tile-38-im.height)//2
    canvas.paste(im,(x,y),im);draw.text(((i%cols)*tile+12,top+(i//cols+1)*tile-31),e['name'],font=small,fill=(26,73,62))
acceptance_unchanged=accepted_unchanged(root)
caption=('首发美术已通过 Unity 验收；动作、FX、控件及来源见独立审阅台。' if acceptance_unchanged
         else '静态素材缩略总览；动作与客户端验收状态见 docs/UNITY_FINAL_ACCEPTANCE.json。')
draw.text((16,canvas.height-35),caption,font=small,fill=(65,85,72))
out=root/'gallery/game-art-overview.jpg';canvas.save(out,quality=91)
record={'file':out.relative_to(root).as_posix(),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'width':canvas.width,'height':canvas.height,'reviewStatus':'pending_user_review','operation':{'type':'reduced_contact_sheet_for_review','newGeneration':False,'upscaled':False,'caption':caption,'statusSource':'docs/UNITY_FINAL_ACCEPTANCE.json','acceptedInputsUnchanged':acceptance_unchanged,'font':font_file.relative_to(root).as_posix(),'fontSha256':hashlib.sha256(font_file.read_bytes()).hexdigest()},'derivedFrom':[{'file':e['file'],'sha256':e['sha256'],'generationRecord':e['generationRecord']} for e in scenes+fish]}
Path(str(out)+'.generation.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'file':str(out),'size':list(canvas.size),'fish':len(fish),'scenes':len(scenes)}))
