// 按本地 HTML 版式输出校对图板。用本机 Microsoft Edge 和 Playwright。
const path=require("path"), {pathToFileURL}=require("url")
const {chromium}=require("playwright")
async function main(){
  const browser=await chromium.launch({channel:"msedge",headless:true})
  try {
    const page=await browser.newPage({viewport:{width:1600,height:1200}})
    const boards=["upper","north","wing","interior","board"]
    if(process.argv.includes("--with-references"))boards.push("film")
    for(const name of boards){
      await page.goto(pathToFileURL(path.join(__dirname,name+".html")).href)
      const info=await page.evaluate(async()=>{
        await document.fonts.ready
        for(const img of document.images) await img.decode()
        return [document.documentElement.scrollWidth,document.documentElement.scrollHeight]
      })
      console.log(name,info)
      const file=name==="north"?"northGuide.jpg":name+".jpg"
      await page.screenshot({path:path.resolve(__dirname,"../../Preview/Hongyi",file),quality:97,fullPage:true})
    }
  }finally{await browser.close()}
}
main().catch(e=>{ console.error(e);process.exitCode=1 })
