// SVG 由本机浏览器排字和栅格化，保留中文尺寸和文字。
const path=require('path'),{pathToFileURL}=require('url')
const {chromium}=require('playwright')
const folder=path.resolve(__dirname,'../../Preview/Academies/FirstFloor')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true})
 try{
  const page=await browser.newPage({viewport:{width:1120,height:928},deviceScaleFactor:3})
  for(const id of process.argv.slice(2)){
    await page.goto(pathToFileURL(path.join(folder,id+'.svg')).href)
    await page.evaluate(()=>document.fonts.ready)
    await page.locator('svg').screenshot({path:path.join(folder,id+'.png')})
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1})
