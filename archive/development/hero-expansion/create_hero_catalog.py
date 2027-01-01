from pathlib import Path
import json,re
R=Path('outputs/empire-earth-gold-customizations');D=R/'assets/heroes';D.mkdir(parents=True,exist_ok=True)
# name / source / weapon / clothing,hair,accent / silhouette details
epochs=[
('Prehistoric', '''Conan|Conan|sword|brown,black,steel|muscle
Red Sonja|Red Sonja|sword|red,red,steel|female hair shield
Spear|Primal|spear|brown,black,bone|muscle hair
Ayla|Chrono Trigger|club|tan,blond,brown|female hair
Takkar|Far Cry Primal|spear|brown,brown,bone|fur
Ka-Zar|Marvel|knife|tan,blond,steel|muscle hair
Shanna|Marvel|spear|gold,blond,brown|female hair
Tarzan|Tarzan|knife|brown,black,bone|muscle hair
Dar|The Beastmaster|sword|brown,blond,steel|hair
Korg|Marvel|hammer|gray,gray,blue|giant rock'''),
('Stone Age', '''Ashitaka|Princess Mononoke|sword|blue,black,red|headband
San|Princess Mononoke|spear|white,black,red|female fur mask
Inuyasha|Inuyasha|sword|red,white,steel|hair ears
Link|The Legend of Zelda|sword|green,blond,gold|cap shield
Mowgli|The Jungle Book|knife|red,black,bone|hair
Kikyo|Inuyasha|bow|white,black,red|female hair skirt
Katniss|The Hunger Games|bow|brown,brown,black|female braid
Atreus|God of War|bow|gold,brown,blue|fur
Revali|The Legend of Zelda|bow|blue,black,white|feather cape
Neytiri|Avatar|bow|blue,black,tan|female ears braid'''),
('Copper Age', '''Gilgamesh|Fate|sword|gold,blond,red|armor cape
Enkidu|Fate|spear|white,green,gold|hair skirt
Scorpion|Mortal Kombat|knife|gold,black,black|mask hood
Sub-Zero|Mortal Kombat|sword|blue,black,white|mask
Liu Kang|Mortal Kombat|staff|red,black,black|headband muscle
Kitana|Mortal Kombat|fan|blue,black,steel|female mask
Jade|Mortal Kombat|staff|green,black,gold|female mask
Pit|Kid Icarus|bow|white,brown,gold|wings skirt
Artemis|DC|bow|green,red,black|female hair
Green Arrow|DC|bow|green,blond,gold|hood beard'''),
('Bronze Age', '''Achilles|Troy|spear|bronze,blond,black|helmet shield
Hercules|Hercules|club|brown,brown,gold|muscle
Xena|Xena Warrior Princess|sword|brown,black,bronze|female armor
Perseus|Clash of the Titans|sword|bronze,brown,steel|armor shield
Kratos|God of War|axe|white,brown,red|muscle beard
Kassandra|Assassins Creed Odyssey|bow|bronze,brown,red|female armor
Wonder Woman|DC|bow|red,black,gold|female tiara skirt
Chiron|Fate|bow|brown,brown,gold|hair
Legolas|The Lord of the Rings|bow|green,blond,steel|ears hair
Hawkeye|Marvel|bow|purple,brown,black|mask'''),
('Dark Age', '''Beowulf|Beowulf|sword|brown,blond,steel|fur beard
Thor|Marvel|hammer|gray,blond,red|armor cape
Thorfinn|Vinland Saga|knife|brown,blond,steel|fur
Ragnar|Vikings|axe|gray,brown,blue|beard
Hiccup|How to Train Your Dragon|sword|black,brown,red|armor
Merida|Brave|bow|green,red,gold|female hair skirt
Ashe|League of Legends|bow|blue,white,steel|female hood cape
Sylvanas|Warcraft|bow|purple,blond,gray|female hood ears
Aloy|Horizon|bow|blue,red,brown|female braid fur
Princess Zelda|The Legend of Zelda|bow|purple,blond,gold|female tiara skirt'''),
('Middle Ages', '''Aragorn|The Lord of the Rings|sword|gray,brown,steel|hair cape
Guts|Berserk|greatsword|black,black,steel|armor cape
Geralt|The Witcher|sword|gray,white,steel|hair armor
Artoria|Fate|sword|blue,blond,steel|female armor skirt
Lancelot|Arthurian fiction|spear|steel,brown,blue|helmet armor shield
Robin Hood|Robin Hood|bow|green,brown,brown|cap
Gandalf|The Lord of the Rings|staff|gray,white,white|hat beard skirt
Frieren|Frieren|staff|white,white,gold|female ears cape
Yennefer|The Witcher|staff|black,black,purple|female hair skirt
Lina Inverse|Slayers|staff|red,red,gold|female cape'''),
('Renaissance', '''Ezio|Assassins Creed|sword|white,brown,red|hood cape
Zorro|The Mask of Zorro|sword|black,black,black|hat mask cape
Musketeer Athos|The Three Musketeers|sword|blue,brown,steel|hat beard cape
Puss in Boots|Shrek|sword|orange,orange,black|ears hat
Siegfried|Soulcalibur|greatsword|steel,blond,blue|armor
Van Helsing|Van Helsing|crossbow|black,brown,steel|hat cape
Vayne|League of Legends|crossbow|red,black,steel|female cape
Trevor Belmont|Castlevania|crossbow|brown,brown,red|cape
Bayonetta|Bayonetta|pistol|black,black,red|female hair
Usopp|One Piece|slingshot|brown,black,gold|cap'''),
('Imperial Age', '''Jack Sparrow|Pirates of the Caribbean|sword|brown,black,red|hat braid beard
Edward Kenway|Assassins Creed|sword|white,blond,blue|hood
Himura Kenshin|Rurouni Kenshin|sword|red,red,white|hair skirt
Roronoa Zoro|One Piece|sword|green,green,black|headband
Tanjiro|Demon Slayer|sword|green,black,black|cape
Alucard|Hellsing|pistol|red,black,white|hat cape
Lady Maria|Bloodborne|pistol|gray,blond,red|female hat cape
Jill Valentine|Resident Evil|pistol|blue,brown,black|female cap
Spike Spiegel|Cowboy Bebop|pistol|blue,green,gold|hair
Jinx|League of Legends|pistol|purple,blue,black|female braid'''),
('Industrial Age', '''Jonathan Joestar|JoJos Bizarre Adventure|sword|blue,blue,gold|muscle
Sherlock Holmes|Sherlock Holmes|knife|brown,brown,gray|cap cape
Vash|Trigun|pistol|red,blond,black|hair cape
John Marston|Red Dead Redemption|rifle|brown,black,black|hat beard
Arthur Morgan|Red Dead Redemption|rifle|blue,brown,brown|hat beard
Annie Oakley|Annie Get Your Gun|rifle|tan,blond,brown|female hat
Winry|Fullmetal Alchemist|pistol|blue,blond,white|female headband
Edward Elric|Fullmetal Alchemist|staff|red,blond,black|braid cape
Roy Mustang|Fullmetal Alchemist|pistol|blue,black,white|cape
Mikasa|Attack on Titan|crossbow|brown,black,red|female cape'''),
('World War I', '''Diana Prince|Wonder Woman film|sword|red,black,gold|female armor shield
Steve Trevor|DC|pistol|brown,blond,tan|cap
Captain Nemo|The League of Extraordinary Gentlemen|sword|white,black,gold|beard hat
Indiana Jones|Indiana Jones|pistol|brown,brown,tan|hat
Lara Croft|Tomb Raider|pistol|blue,brown,brown|female braid
Lawrence|Lawrence of Arabia film|rifle|white,blond,gold|hood skirt
Tanya Degurechaff|Saga of Tanya the Evil|rifle|green,blond,gray|female cap
Porco Rosso|Porco Rosso|pistol|tan,brown,red|hat
Corto Maltese|Corto Maltese|pistol|blue,black,gold|cap
Sakura Shinguji|Sakura Wars|sword|pink,black,red|female hair skirt'''),
('World War II', '''Captain America|Marvel|shield|blue,blond,red|mask shield
Wolverine|Marvel|claws|gold,black,blue|mask ears muscle
Hellboy|Hellboy|pistol|red,black,brown|horns cape
The Rocketeer|The Rocketeer|pistol|brown,brown,bronze|helmet pack
Peggy Carter|Marvel|pistol|blue,brown,red|female hat
B J Blazkowicz|Wolfenstein|rifle|tan,blond,brown|muscle
Solid Snake|Metal Gear|rifle|gray,brown,blue|headband
Agent 47|Hitman|pistol|black,tan,red|tie
Revy|Black Lagoon|pistol|brown,brown,black|female hair
Integra Hellsing|Hellsing|pistol|green,blond,red|female hair'''),
('Modern Age', '''Rambo|Rambo|knife|green,black,red|muscle headband
Batman|DC|claws|gray,black,black|mask ears cape
Black Panther|Marvel|claws|black,black,steel|mask ears
Black Widow|Marvel|pistol|black,red,gray|female hair
John Wick|John Wick|pistol|black,black,white|hair beard tie
Sarah Connor|Terminator|rifle|black,blond,gray|female muscle
Ellen Ripley|Alien|rifle|tan,brown,green|female hair
Punisher|Marvel|rifle|black,black,white|armor
Leon Kennedy|Resident Evil|pistol|blue,blond,brown|hair
Riza Hawkeye|Fullmetal Alchemist|rifle|blue,blond,gold|female hair'''),
('Digital Age', '''Raiden|Metal Gear Rising|sword|steel,white,blue|armor hair
Cloud Strife|Final Fantasy VII|greatsword|black,blond,steel|hair armor
Sephiroth|Final Fantasy VII|greatsword|black,white,steel|hair cape
Motoko Kusanagi|Ghost in the Shell|rifle|purple,purple,gray|female hair
Major|Hellsing|pistol|white,blond,black|coat
Neo|The Matrix|pistol|black,black,black|cape
Trinity|The Matrix|pistol|black,black,steel|female hair
Adam Jensen|Deus Ex|rifle|black,brown,gold|beard coat
Judy Alvarez|Cyberpunk 2077|pistol|purple,green,black|female hair
Tracer|Overwatch|pistol|orange,brown,white|female pack'''),
('Nano Age', '''Master Chief|Halo|rifle|green,black,gold|helmet armor
Samus Aran|Metroid|rifle|orange,blond,red|female helmet armor
Doom Slayer|Doom|rifle|green,brown,gray|helmet armor muscle
Genji|Overwatch|sword|steel,black,green|helmet armor
2B|NieR Automata|sword|black,white,white|female mask skirt
9S|NieR Automata|sword|black,white,gold|mask
Iron Man|Marvel|rifle|red,brown,gold|helmet armor
RoboCop|RoboCop|pistol|steel,black,black|helmet armor
Alita|Battle Angel Alita|sword|purple,black,steel|female armor hair
Mega Man|Mega Man|rifle|blue,black,blue|helmet armor'''),
('Space Age', '''Luke Skywalker|Star Wars|saber|black,blond,green|hair
Leia Organa|Star Wars|pistol|white,brown,steel|female skirt
Ahsoka Tano|Star Wars|saber|blue,orange,white|female horns
Obi-Wan Kenobi|Star Wars|saber|tan,brown,blue|beard cape
Rey|Star Wars|saber|white,brown,gold|female skirt
Commander Shepard|Mass Effect|rifle|black,brown,red|armor
Garrus Vakarian|Mass Effect|rifle|blue,gray,steel|armor mask
Sarah Kerrigan|StarCraft|rifle|purple,red,black|female horns
Jim Raynor|StarCraft|rifle|blue,brown,gray|armor beard
Spike Spartan|Halo inspired original|rifle|white,black,blue|helmet armor''')]
rows=[]
for epoch,(label,body) in enumerate(epochs):
 for i,line in enumerate(body.splitlines()):
  name,source,weapon,palette,features=line.split('|');idx=len(rows);ranged=weapon in ['bow','crossbow','rifle','pistol','slingshot','staff','fan']
  rows.append(dict(index=idx,id=900+idx,epoch=epoch,epoch_name=label,name=name,source=source,weapon=weapon,palette=palette.split(','),features=features.split(),producer=34 if epoch==0 or not ranged else 54,model=f'nh_hero_{idx:03d}',name_string=61000+idx,description_string=62000+idx))
assert len(rows)==150 and len({r['name'] for r in rows})==150
(D/'catalog.json').write_text(json.dumps({'schema':1,'units':rows},indent=2)+'\n',encoding='utf8');print('catalog',len(rows))
