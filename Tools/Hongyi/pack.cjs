// npm install --no-save esbuild@0.25.12 three@0.185.1
const fs = require("node:fs"), z = require("node:zlib"), path = require("node:path")
const {buildSync}=require("esbuild")
const withReferences=process.argv.includes("--with-references")
const root = path.resolve(__dirname,"../.."), dest = path.join(root,"Preview/Hongyi")
const read=(...a)=>fs.readFileSync(path.join(...a))
const license=read(path.dirname(require.resolve("three")),"../LICENSE").toString()
const views=JSON.parse(read(__dirname,"views.json"))
const bundle=buildSync({entryPoints:[path.join(__dirname,"viewer.js")],minify:true,
  bundle:true,format:"iife",write:false,legalComments:"inline",target:"es2022",
  define:{__WITH_REFERENCES__:String(withReferences)},
  nodePaths:(process.env.NODE_PATH||"").split(path.delimiter).filter(Boolean)})
const model=z.gzipSync(read(root,"SourceArt/Hongyi/Hongyi.glb")).toString("base64")
// Blender 的 JPEG 注释含本机工程路径。只跳过注释段，保留色彩配置和压缩图像。
function renderURL(view){
  const jpg=read(dest,view.id+".jpg")
  const chunks=[]
  let start=0
  for(let pos=2;pos<jpg.length && jpg[pos+1]!==0xda;){
    const size=jpg.readUInt16BE(pos+2)
    if(jpg[pos]!==0xff || size<2 || pos+size+2>jpg.length)throw Error("Invalid JPEG: "+view.id)
    if(jpg[pos+1]===0xfe){
      chunks.push(jpg.subarray(start,pos))
      start=pos+size+2
    }
    pos+=size+2
  }
  chunks.push(jpg.subarray(start))
  return "data:image/jpeg;base64,"+Buffer.concat(chunks).toString("base64")
}
const photos=views.map(renderURL)
const data={model,views,photos}
if(withReferences){
  data.frames=Object.fromEntries([["00:00.87","south"],["00:09.87","se"],["00:12.16","lobby"]]
    .map(([time,file])=>[time,"data:image/jpeg;base64,"+read(dest,"ref_"+file+".jpg").toString("base64")]))
}
const template=read(__dirname,"viewer.html").toString()
const app="/* "+license+" */\n"+bundle.outputFiles[0].text.replace(/<\/script/gi,"<\\/script")
const page=template.replace("__APP__",()=>app).replace("__DATA__",()=>JSON.stringify(data))
const filename=withReferences?"弘毅楼.html":"弘毅楼-模型.html"
fs.writeFileSync(path.join(dest,filename),page)
console.log(filename+" · "+views.length+" views · "+(Buffer.byteLength(page)/1e6).toFixed(1)+" MB")
