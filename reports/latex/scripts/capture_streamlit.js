async (page) => {
  // Playwright MCP browser_run_code_unsafe(filename=...). No image resampling.
  const output = 'reports/latex/figures/streamlit/';
  const context = await page.context().browser().newContext({viewport:{width:1920,height:1080},deviceScaleFactor:2});
  const p = await context.newPage();
  await p.emulateMedia({reducedMotion:'reduce'});
  const errors=[],requests=[],shots=[];
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  p.on('requestfailed',r=>{if(!r.failure()?.errorText.includes('ERR_ABORTED'))requests.push(r.url());});
  const names=['Overview','Predict Machine Failure','Model Performance','About Project'];
  const titles=['Machine health, in context','Inspect a machine observation','Model performance','A reproducible research pipeline'];
  async function ready(i){
    await p.getByRole('heading',{name:titles[i],exact:true}).waitFor({timeout:90000});
    if(i===0)await p.waitForFunction(()=>document.querySelectorAll('.js-plotly-plot').length===4);
    if(i===1){
      await p.getByText('3 of 3 models available',{exact:false}).waitFor({timeout:90000});
      await p.waitForFunction(()=>document.querySelectorAll('input[type="number"]').length===5);
      await p.getByRole('combobox',{name:'Machine type',exact:true}).waitFor();
    }
    if(i===2)await p.getByRole('button',{name:'Download historical test metrics',exact:true}).waitFor({timeout:90000});
    if(i===3)await p.getByRole('link',{name:'Inference contract',exact:true}).waitFor();
    await p.waitForFunction(()=>!document.querySelector('[data-testid="stStatusWidget"]'));
    await p.waitForFunction(()=>[...document.querySelectorAll('.js-plotly-plot')].every(e=>Math.abs(Number(e.querySelector('svg.main-svg')?.getAttribute('width'))-e.getBoundingClientRect().width)<2));
    await p.evaluate(()=>document.fonts.ready);
    if(await p.locator('[data-testid="stException"]').count())throw Error('Application exception');
  }
  async function nav(i){await p.getByRole('link',{name:names[i],exact:true}).first().click();await ready(i);}
  async function snap(name,locator){
    if(locator)await locator.evaluate(e=>{
      const main=document.querySelector('[data-testid="stMain"]');
      main.scrollTo({top:main.scrollTop+e.getBoundingClientRect().top-main.getBoundingClientRect().top-80,behavior:'instant'});
    });
    else await p.locator('[data-testid="stMain"]').evaluate(e=>e.scrollTo({top:0,behavior:'instant'}));
    await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    const buffer=await p.screenshot({path:output+name+'.png',scale:'device'});
    const w=buffer.readUInt32BE(16),h=buffer.readUInt32BE(20);
    if(w!==3840||h!==2160)throw Error('Not genuine 4K');
    shots.push({file:name+'.png',width:w,height:h,dpr:await p.evaluate(()=>devicePixelRatio),viewport:await p.viewportSize(),url:p.url(),scope:'Viewport réel ; la page peut défiler ; aucune modification des pixels'});
  }
  await p.goto('http://127.0.0.1:8503/');await ready(0);
  const expand=p.getByRole('button',{name:'Expand sidebar',exact:true});if(await expand.isVisible())await expand.click();
  await snap('overview_4k');
  await snap('overview_statistics_4k',p.locator('.st-key-summary'));
  await snap('operating_envelope_4k',p.getByRole('heading',{name:'Explore the operating envelope',exact:true}));
  await nav(1);await snap('prediction_initial_4k');
  await p.getByRole('combobox',{name:'Machine type',exact:true}).click();await p.getByRole('option',{name:'L',exact:true}).click();
  const values=[300.8,311.8,1417,43.4,223];const inputs=p.locator('input[type="number"]');
  // DOM order follows the thermal column then mechanical column.
  for(let i=0;i<5;i++)await inputs.nth(i).fill(String(values[i]));
  await snap('prediction_filled_4k',p.getByRole('heading',{name:'Operating parameters',exact:true}));
  await p.getByRole('button',{name:'Run independent predictions',exact:true}).click();
  await p.getByRole('heading',{name:'Independent model results',exact:true}).waitFor({timeout:90000});
  await p.waitForFunction(()=>document.querySelectorAll('[class*="st-key-mg_panel_normal_"], [class*="st-key-mg_panel_failure_"]').length===3);
  await ready(1);
  await snap('prediction_results_4k',p.getByRole('heading',{name:'Independent model results',exact:true}));
  await nav(2);await snap('performance_4k');
  await snap('confusion_4k',p.getByRole('heading',{name:'Where do errors occur?',exact:true}));
  await p.getByText('ROC',{exact:true}).click();await p.getByText('ROC · ranking normal and failure records',{exact:true}).waitFor();await ready(2);
  await snap('roc_4k',p.getByRole('heading',{name:'ROC and precision–recall curves',exact:true}));
  await p.getByText('Precision–recall',{exact:true}).click();await p.getByText('Precision–recall · detecting the rare class',{exact:true}).waitFor();await ready(2);
  await snap('pr_4k',p.getByRole('heading',{name:'ROC and precision–recall curves',exact:true}));
  await p.getByText('Random Forest feature importance',{exact:true}).click();
  await p.getByText('Random Forest · saved impurity importance',{exact:true}).waitFor();
  await p.waitForFunction(()=>document.querySelector('.st-key-mg_detail_importance').getBoundingClientRect().height>600);
  await ready(2);await snap('importance_4k',p.getByText('Random Forest · saved impurity importance',{exact:true}));
  await nav(3);await snap('about_4k');
  await snap('about_provenance_4k',p.getByRole('heading',{name:'Data and provenance',exact:true}));
  await snap('about_training_4k',p.getByRole('heading',{name:'Training, selection and evaluation',exact:true}));
  const result={date:'2026-12-09',sourceCommit:'d109d7a',browser:await p.evaluate(()=>navigator.userAgent),errors,failedRequests:requests,shots};
  if(errors.length||requests.length)throw Error(JSON.stringify(result));
  return result;
}
