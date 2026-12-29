i=0
while IFS='|' read id pat; do d=$(ls -d /home/claude/m/z/$pat*/*/); f=$(ls "$d"*texture.fbx); [ -f chk/mod/$id.0.raw ] || node --max-old-space-size=5500 conv.mjs "$f" chk/mod/$id 32000 9000 2>&1 | grep -v ANTIAL
 b="${f%.fbx}"; [ -f chk/mod/$id.jpg ] || node -e "
const s=require('sharp');s.cache(false);const b=process.argv[1],o=process.argv[2];(async()=>{await s(b+'.png',{limitInputPixels:false}).resize(2048,2048).removeAlpha().jpeg({quality:93}).toFile(o+'.jpg');await s(b+'_normal.png',{limitInputPixels:false}).resize(1024,1024).removeAlpha().png().toFile(o+'_n.png');for(const k of['metallic','roughness'])await s(b+'_'+k+'.png',{limitInputPixels:false}).resize(1024,1024).removeAlpha().greyscale().png().toFile(o+'_'+k[0]+'.png');console.log((await s(b+'.png',{limitInputPixels:false}).metadata()).width)})()" "$b" chk/mod/$id
done <<L
azure|Azure
gol|Gol
lechero|Carro
wanderbus|Cosmic
cruiser|Dream
escort|Escort
fiat|Fiat
r5|Hovering
indio|Indio
mehari|M*hari
omnibus|*mnibus
patrullero|Patru
taxi|Taxi
vespa|Vespa
chevette|Chevette
L
