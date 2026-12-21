const {chromium} = require(process.argv[2])
const path = require('path')
const {pathToFileURL} = require('url')
const fs = require('fs')
const assert = require('node:assert/strict')
const checked = name => path.join(__dirname, 'Checks', name)
const root = path.resolve(__dirname, '..')
fs.mkdirSync(checked(''), {recursive:true})
;(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.argv[3]})
  try {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror', x=>errors.push(String(x)))
    page.on('requestfailed', x=>errors.push(x.url()))
    await page.goto(pathToFileURL(path.join(root,'index.html')).href)
    const status = await page.evaluate(async () => {
      const links = Array.from(document.links).map(a=>a.getAttribute('href'))
      const refs = links.filter(a=>a.startsWith('#'))
      const external = Array.from(new Set(links.filter(a=>a.startsWith('https:'))))
      const pictures = Array.from(document.images)
      await Promise.all(pictures.map(x=>x.decode()))
      const noMatch = Array.from(document.querySelectorAll('main article')).filter(a=>{
        const id = a.id.split('-')[1]
        const x = a.querySelector('.external')
        return x.textContent!==id || !x.href.split('/').includes(id)
      })
      return {photos:pictures.length, badRefs:refs.filter(x=>!document.querySelector(x)), external, wrong:noMatch.length}
    })
    assert.equal(status.photos,22)
    assert.equal(status.wrong,0)
    assert.equal(status.badRefs.length,0)
    assert(status.external.every(x=>/^https:\/\/(?:www\.roblox\.com\/(?:users\/\d+\/profile|communities\/\d+|catalog\/\d+(?:\/ROBLOX-Girl-Torso)?)|create\.roblox\.com\/store\/asset\/\d+)$/.test(x)))
    console.log('Validated',status.photos,'source previews and ID links,',status.external.length,'unique Roblox URLs')
    fs.writeFileSync(checked('links.txt'),status.external.join('\n'))
    for (const width of [1440,1024,922,768,620,390,361,320]) {
      await page.setViewportSize({width,height:width>750?960:840})
      await page.evaluate(()=>window.scrollTo(0,0))
      const overflow = await page.evaluate(()=>[
        document.documentElement.scrollWidth-innerWidth,
        ...Array.from(document.querySelectorAll('main article,.line,.copy,.source,.credit')).map(x=>x.scrollWidth-x.clientWidth).filter(v=>v>1)
      ])
      console.log('Width',width,'overflow',overflow)
      assert.deepEqual(overflow,[0])
      assert(await page.evaluate(()=>Array.from(document.querySelectorAll('main img')).every(x=>x.clientHeight>30 && x.clientWidth>30)))
      if (width===1440 || width===390) {
        await page.screenshot({path:checked('top'+width+'.png')})
        if (width>400) {
          await page.screenshot({path:checked('full.png'),fullPage:true})
          await page.pdf({path:checked('print-test.pdf'),printBackground:true,preferCSSPageSize:true})
        }
        await page.locator('#source-5805264543 .photo').click()
        await page.locator('#item .strip button').nth(2).click()
        await page.locator('#item img').evaluate(x=>x.decode())
        await page.screenshot({path:checked('inspect'+width+'.png')})
        await page.keyboard.press('ArrowRight')
        await page.locator('#item h3').getByText('Geto').count()
        assert.equal(await page.locator('#item h3').innerText(),'Geto')
        await page.keyboard.press('Escape')
        assert.equal(await page.locator('dialog').isVisible(),false)
      }
    }
    await page.setViewportSize({width:1200,height:900})
    await page.locator('main article .photo').first().click()
    let shots=0
    for (let i=0;i<22;i++) {
      await page.locator('#item img').evaluate(x=>x.decode())
      const tabs = page.locator('#item .strip button')
      for(let j=1;j<await tabs.count();j++){
        await tabs.nth(j).click()
        await page.locator('#item img').evaluate(x=>x.decode())
        shots++
      }
      await page.locator('#next').click()
    }
    assert.equal(shots,16)
    assert.equal(await page.locator('#item h3').innerText(),'Ijichi')
    await page.locator('#close').click()
    assert.deepEqual(errors,[])
    console.log('Checked',shots,'Studio views and all 22 inspector states.')
  } finally {
    await browser.close()
  }
})().catch(err=>{console.error(err);process.exitCode = 1})
