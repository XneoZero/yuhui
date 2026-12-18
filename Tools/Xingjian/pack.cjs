// 用本地 GLB 和渲染图构建可直接双击的单文件查看页。
const fs = require("node:fs")
const path = require("node:path")
const zlib = require("node:zlib")
const { buildSync } = require("esbuild")
const root = path.resolve(__dirname, "../..")
const preview = path.join(root, "Preview", "Xingjian")
const inside = process.argv.includes("--inside")
const filename = inside ? "Xingjian-Interior.glb" : "Xingjian.glb"
const read = (...parts) => fs.readFileSync(path.join(...parts))
const license = read(path.dirname(require.resolve("three")), "../LICENSE").toString()
const bundle = buildSync({
  entryPoints: [path.join(__dirname, "viewer.js")],
  nodePaths: (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean),
  bundle: true, minify: true, write: false, target: "es2022",
  format: "iife", legalComments: "inline"
})
const glb = read(root, "SourceArt", "Xingjian", filename)
if (glb.toString("ascii", 0, 4) !== "glTF" || glb.readUInt32LE(8) !== glb.length)
  throw Error("请先完整导出 " + filename)
const model = zlib.gzipSync(glb).toString("base64")
const hero = read(preview, inside ? "level1.jpg" : "hero.jpg").toString("base64")
const script = "/* " + license + " */\n" + bundle.outputFiles[0].text
const page = read(__dirname, "viewer.html").toString()
  .replace("__MODE__", inside ? "inside" : "exterior")
  .replace("__DOWNLOAD__", filename)
  .replaceAll("__SUBTITLE__", inside ? "内部结构" : "玉林市育辉高级中学")
  .replaceAll("__SUBJECT__", inside ? "内部结构" : "外观")
  .replace("__APP__", () => script.replace(/<\/script/gi, "<\\/script"))
  .replace("__GLB__", () => model)
  .replace("__HERO__", () => hero)
const output = path.join(preview, inside ? "内部结构.html" : "行健体艺馆.html")
fs.writeFileSync(output, page)
console.log(output, (Buffer.byteLength(page)/1e6).toFixed(2), "MB")
