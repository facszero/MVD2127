// Alivia los GLB del visor: texturas webp y atributos compactos; las posiciones quedan en metros porque el reparto ignora los nodos
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {quantize,textureCompress,prune,dedup} from '@gltf-transform/functions';import sharp from 'sharp';import fs from 'fs';
const [,,A,B]=process.argv,io=new NodeIO().registerExtensions(ALL_EXTENSIONS);fs.mkdirSync(B,{recursive:true});let t=0;
for(const f of fs.readdirSync(A)){const d=await io.read(A+'/'+f),ex=d.getRoot().getAsset().extras;
 await d.transform(quantize({pattern:/^(NORMAL|TEXCOORD_\d|JOINTS_\d|WEIGHTS_\d|TANGENT)$/}),textureCompress({encoder:sharp,targetFormat:'webp',resize:[1024,1024],quality:80}),prune({keepAttributes:false,keepLeaves:true}));
 const a=d.getRoot().getAsset();if(ex)a.extras=ex;await io.write(B+'/'+f,d);const s=fs.statSync(B+'/'+f).size;t+=s;console.log(f,(fs.statSync(A+'/'+f).size/1e6).toFixed(2),'->',(s/1e6).toFixed(2),d.getRoot().listScenes().length,JSON.stringify(a.extras||{}))}console.log('total',(t/1e6).toFixed(1));
