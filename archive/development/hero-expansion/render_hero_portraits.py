from pathlib import Path
import sys,json
W=Path.cwd();R=W/'outputs/empire-earth-gold-customizations';sys.path.insert(0,str(R/'tools'));import generate_hero_assets as g
from PIL import Image,ImageDraw
rows=json.loads((g.D/'catalog.json').read_text())['units'];sheet=Image.new('RGB',(10*96,15*110),(29,31,36));sd=ImageDraw.Draw(sheet)
for row in rows:
 colors=[g.COLORS[x] for x in row['palette']]+[g.COLORS['black'],(191,142,108),g.COLORS['steel'],g.COLORS[row['palette'][2]],(229,218,190)]
 if row['name'] in ['Korg','Hellboy','Neytiri','Ahsoka Tano']:colors[4]={'Korg':g.COLORS['gray'],'Hellboy':g.COLORS['red'],'Neytiri':g.COLORS['blue'],'Ahsoka Tano':g.COLORS['orange']}[row['name']]
 icon=g.render(g.mesh(row,0),colors,portrait=True).resize((64,64),Image.Resampling.LANCZOS);draw=ImageDraw.Draw(icon);draw.rectangle((0,0,63,63),outline=(176,171,145),width=2);draw.line((2,61,61,61),fill=(18,18,21),width=2)
 (g.A/f"but_{row['model']}.sst").write_bytes(g.sst(icon));x=row['index']%10*96;y=row['index']//10*110;sheet.paste(icon.resize((88,88)),(x+4,y));sd.text((x+2,y+90),row['name'][:16],fill=(228,228,215))
sheet.save(g.D/'portraits-preview.png');print('150 portraits rendered')
