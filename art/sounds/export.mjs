// node export.mjs OUT : writes every sound of the app into the folder OUT, as 16-bit mono WAV at 48 kHz.
import fs from "node:fs";
const OUT=process.argv[2];if(!OUT){console.error("usage: node export.mjs OUT");process.exit(1)}
const CUES=new Function(fs.readFileSync(new URL("./synth.js",import.meta.url),"utf8")+";return CUES")();
fs.mkdirSync(OUT,{recursive:true});
for(const[cue,v]of Object.entries(CUES))for(const[i,x]of(Array.isArray(v)?v:[v]).entries()){
  const b=Buffer.alloc(44+x.length*2);b.write("RIFF",0);b.writeUInt32LE(36+x.length*2,4);b.write("WAVEfmt ",8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(48000,24);b.writeUInt32LE(96000,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write("data",36);b.writeUInt32LE(x.length*2,40);
  x.forEach((y,k)=>b.writeInt16LE(Math.round(y*32767),44+k*2));fs.writeFileSync(`${OUT}/${cue}${Array.isArray(v)?i+1:""}.wav`,b)}
