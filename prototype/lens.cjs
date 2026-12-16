const path = require('node:path');
const readline = require('node:readline');
const { chromium } = require('playwright');
async function search(page, bytes) {
  await page.goto('https://images.google.com/?hl=en', {waitUntil:'load', timeout:45000});
  await page.locator('[aria-label="Search by image"],[aria-label="Telusuri pakai gambar"]').first().click({timeout:30000});
  await page.locator('input[name=encoded_image]').first().setInputFiles({name:'query.jpg',mimeType:'image/jpeg',buffer:bytes});
  await page.waitForURL(u=>u.pathname.includes('search') || u.pathname.includes('sorry') || u.hostname==='lens.google.com',{timeout:45000});
  await page.waitForTimeout(2500);
  if (page.url().includes('/sorry/') || await page.locator('iframe[src*="recaptcha"]').count()) {
    console.error('Google meminta verifikasi manusia di Chrome. Proses menunggu hingga 15 menit.');
    await page.waitForFunction(()=>!location.pathname.includes('/sorry/') && !document.querySelector('iframe[src*="recaptcha"]'),null,{timeout:900000});
    await page.waitForTimeout(3500);
  }
  const tab=page.getByText(/^(Visual matches|Kecocokan visual)$/i).first();
  if(await tab.isVisible()) await tab.click();
  await page.waitForTimeout(2500);
  const rows=[];
  const seen=new Set();
  for(let section=0;section<6 && rows.length<20;section++){
    const pictures=page.locator('img');
    const meta=await pictures.evaluateAll(imgs=>imgs.map((im,i)=>{
      const rect=im.getBoundingClientRect();
      if(rect.width<72 || rect.height<65 || rect.top>innerHeight || rect.bottom<0 || !im.naturalWidth) return null;
      let parent=im, link;
      for(let k=0;k<6 && parent;k++,parent=parent.parentElement){
        link=parent.closest('a[href]')||parent.querySelector('a[href]');
        if(link)break;
      }
      if(!link)return null;
      let u=new URL(link.href);
      if(u.pathname==='/url' || u.pathname==='/imgres'){
        const target=u.searchParams.get('imgrefurl')||u.searchParams.get('q')||u.searchParams.get('url');
        if(!target||!target.startsWith('https://'))return null;
        u=new URL(target);
      }
      if(u.protocol!=='https:' || /(^|\.)google\.[a-z.]+$/.test(u.hostname))return null;
      return {i,url:u.href,title:(im.alt||link.innerText||u.hostname).slice(0,180)};
    }).filter(Boolean));
    for(const {i,url,title} of meta){
      if(seen.has(url)||rows.length>=20)continue;
      try{
        const thumb=await pictures.nth(i).screenshot({type:'jpeg',quality:95,timeout:2500});
        rows.push({url,title,image:thumb.toString('base64')});
        seen.add(url);
      }catch{}
    }
    await page.mouse.wheel(0,600);
    await page.waitForTimeout(650);
  }
  if (!rows.length) {
    const text=await page.locator('body').innerText();
    if(!/no (visual )?(matches|results)|tidak ada hasil/i.test(text))
      throw Error('Hasil Lens belum dapat dibaca. Periksa tampilan atau verifikasi Google di Chrome.');
  }
  return rows;
}

(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:false});
 try{
   const page=await browser.newPage({locale:'en-US',viewport:{width:1280,height:850}});
   for await(const line of readline.createInterface({input:process.stdin})){
     try{console.log(JSON.stringify({rows:await search(page,Buffer.from(line,'base64'))}));}
     catch(e){console.log(JSON.stringify({error:e.message.split('\n')[0].slice(0,200)}));break;}
   }
 }finally{await browser.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1});

