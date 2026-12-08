async (page) => {
  // Playwright MCP: browser_run_code_unsafe(filename='tests/browser_verification.js').
  // Start the local app on 8503; screenshots are original browser viewport captures.
  const output = 'docs/premium/';
  const checks = [], errors = [], failedRequests = [], downloads = [];
  const ensure = (value, message) => { if (!value) throw new Error(message); };
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type()==='error') errors.push(message.text()); });
  page.on('requestfailed', request => { if (!request.failure()?.errorText.includes('ERR_ABORTED')) failedRequests.push(request.url()); });
  const names = ['Overview','Predict Machine Failure','Model Performance','About Project'];
  const headings = ['Machine health, in context','Inspect a machine observation','Model performance','A reproducible research pipeline'];
  const expand = async () => {
    const sidebar = page.locator('[data-testid="stSidebar"]');
    if (!(await sidebar.isVisible())) await page.getByRole('button',{name:'Expand sidebar',exact:true}).click();
    await sidebar.waitFor({state:'visible'});
  };
  const collapse = async () => {
    const sidebar = page.locator('[data-testid="stSidebar"]');
    if (await sidebar.isVisible()) {
      await sidebar.hover();
      await page.getByRole('button',{name:'Collapse sidebar',exact:true}).click();
    }
    await sidebar.waitFor({state:'hidden'});
  };
  const ready = async index => {
    await page.getByRole('heading',{name:headings[index],exact:true}).waitFor({timeout:90000});
    if(index===0) await page.waitForFunction(()=>document.querySelectorAll('.js-plotly-plot').length===4);
    if(index===1) {await page.getByRole('button',{name:'Run independent predictions',exact:true}).waitFor(); await page.waitForFunction(()=>document.querySelectorAll('input[type="number"]').length===5);}
    if(index===2) {await page.getByRole('button',{name:'Download historical test metrics',exact:true}).waitFor({timeout:90000}); await page.waitForFunction(()=>document.querySelectorAll('.js-plotly-plot').length>=4);}
    if(index===3) await page.getByRole('link',{name:'Inference contract',exact:true}).waitFor();
    await page.waitForFunction(()=>!document.querySelector('[data-testid="stStatusWidget"]'));
    await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  };
  const navigate = async index => {await expand();await page.getByRole('link',{name:names[index],exact:true}).first().click();await ready(index);};
  const screenshot = async filename => {
    // Wait for native-grid resizing to reach the actual Plotly SVG.
    await page.waitForFunction(()=>[...document.querySelectorAll('.js-plotly-plot')].every(e=>Math.abs(Number(e.querySelector('svg.main-svg')?.getAttribute('width'))-e.getBoundingClientRect().width)<2));
    await page.waitForFunction(()=>!document.querySelector('[data-testid="stStatusWidget"]'));
    await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
    try {await page.screenshot({path:output + filename});}
    catch(e){if(!String(e).includes('unknown error, open'))throw e;await page.screenshot({path:output + filename});}
  };
  const topCapture = async filename => {await page.locator('main').evaluate(e=>e.scrollTo({top:0,behavior:'instant'})); await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));await screenshot(filename);};
  const section = async (name, filename) => {await page.getByRole('heading',{name,exact:true}).evaluate(e=>{const main=document.querySelector('main');main.scrollTo({top:main.scrollTop+e.getBoundingClientRect().top-80,behavior:'instant'})});await screenshot(filename);};
  const field = name => page.getByRole('spinbutton',{name,exact:true});
  const submit = () => page.getByRole('button',{name:'Run independent predictions',exact:true}).click();
  for (const [width,height,label] of [[1440,1000,'desktop'],[768,1024,'tablet'],[390,844,'mobile'],[320,800,'reflow']]) {
    await page.setViewportSize({width,height});
    await page.goto('http://127.0.0.1:8503/');
    await ready(0);
    if(width>=1000) await expand();
    for(let index=0;index<4;index++) {
      if(index)await navigate(index);
      if(width<1000)await collapse();
      if(index===1) {
        if(width===1440) await topCapture('prediction-form-desktop.png');
        await submit();
        await page.getByText('Model score',{exact:true}).nth(2).waitFor();
        await page.locator('.mg-footer').waitFor();
        ensure(await page.getByText('Model score',{exact:true}).count()===3,'Expected three independent predictions');
        if(width===1440) {
          await section('Independent model results','prediction-results-desktop.png');
          await field('Air temperature [K]').fill('0');await submit();await page.getByText(/must be positive/).waitFor();
          ensure(await page.getByText('Model score',{exact:true}).count()===0,'Invalid inputs must clear stale results');
          for(const [name,value] of [['Air temperature [K]','300.8'],['Process temperature [K]','311.8'],['Rotational speed [rpm]','1417'],['Torque [Nm]','43.4'],['Tool wear [min]','223']])await field(name).fill(value);
          await page.getByRole('combobox',{name:'Machine type',exact:true}).click();await page.getByRole('option',{name:'L',exact:true}).click();
          await submit();await page.getByText(/Models disagree on this observation/).waitFor();
          await field('Torque [Nm]').fill('100');await submit();await page.getByText(/Torque.*extrapolating/).waitFor();
          await page.getByRole('button',{name:'Reset observation',exact:true}).click();
          await page.waitForFunction(()=>Number(document.querySelector('input[aria-label="Air temperature [K]"]').value)===300);
          ensure(await page.getByText('Model score',{exact:true}).count()===0,'Reset must clear results');
          // Session state must preserve an edited observation across page navigation.
          await field('Torque [Nm]').fill('43');await submit();await page.getByText('Model score',{exact:true}).nth(2).waitFor();
          await navigate(3);await navigate(1);ensure(Number(await field('Torque [Nm]').inputValue())===43,'Observation did not persist across navigation');
          await page.getByRole('button',{name:'Reset observation',exact:true}).click();
        }
      }
      if(index===2 && width===1440) {
        const selector=page.getByRole('combobox',{name:'Confusion matrix model',exact:true});
        await selector.focus();await selector.press('ArrowDown');await selector.press('Enter');
        await page.getByText('11 / 51',{exact:true}).waitFor();
        await ready(2);
        await selector.click();
        await page.getByRole('option',{name:'Random Forest',exact:true}).click();
        await page.getByText('8 / 51',{exact:true}).waitFor();
        await section('Where do errors occur?','confusion-desktop.png');
        await page.getByText('ROC',{exact:true}).click();
        await page.getByText('ROC · ranking normal and failure records',{exact:true}).waitFor();
        await section('ROC and precision–recall curves','roc-desktop.png');
        await page.getByText('Precision–recall',{exact:true}).click();
        await page.getByText('Precision–recall · detecting the rare class',{exact:true}).waitFor();
        await section('ROC and precision–recall curves','pr-desktop.png');
        await page.getByText('Random Forest feature importance',{exact:true}).click();
        await page.getByText('Random Forest · saved impurity importance',{exact:true}).waitFor();
        await page.waitForFunction(()=>document.querySelectorAll('.js-plotly-plot').length===5);
        await page.getByText('Random Forest feature importance',{exact:true}).evaluate(e=>{const main=document.querySelector('main');main.scrollTo({top:main.scrollTop+e.getBoundingClientRect().top-80,behavior:'instant'})});
        await screenshot('importance-desktop.png');
        await page.getByText('Random Forest feature importance',{exact:true}).click();
        await page.getByText('Curve data and reproducible source scores',{exact:true}).click();
        await page.getByRole('button',{name:'Download test curve source scores',exact:true}).waitFor();
        for(const [name,count] of [['Download historical test metrics',4],['Download test curve source scores',4501]]) {
          const pending=page.waitForEvent('download');await page.getByRole('button',{name,exact:true}).click();const download=await pending;
          downloads.push({name,expectedRows:count-1,path:await download.path(),filename:download.suggestedFilename()});
        }
      }
      const dimensions=await page.evaluate(()=>({viewport:innerWidth,root:document.documentElement.scrollWidth,
        main:document.querySelector('main').scrollWidth,mainClient:document.querySelector('main').clientWidth,
        charts:[...document.querySelectorAll('.js-plotly-plot')].map(e=>({left:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right}))}));
      ensure(dimensions.root<=width+1 && dimensions.main<=dimensions.mainClient+1,`Overflow ${names[index]} ${width}`);
      ensure(dimensions.charts.every(c=>c.left>=-1 && c.right<=width+1),`Chart outside viewport ${names[index]} ${width}`);
      ensure(await page.locator('[data-testid="stException"]').count()===0,'Application exception');
      const suffix=['overview','prediction','performance','about'][index];
      await topCapture(`${suffix}-${label}.png`);
      checks.push({page:names[index],width,height,...dimensions});
    }
  }
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.keyboard.press('Tab');
  const keyboard=await page.evaluate(()=>({focused:document.activeElement?.tagName,outline:getComputedStyle(document.activeElement).outlineStyle,reducedMotion:matchMedia('(prefers-reduced-motion: reduce)').matches}));
  ensure(keyboard.focused!=='BODY','Keyboard focus unavailable');
  ensure(errors.length===0,'Browser errors: '+errors.join('; '));ensure(failedRequests.length===0,'Failed requests: '+failedRequests.join('; '));
  const report={checks,downloads,keyboard,consoleErrors:errors,failedRequests,viewportCaptures:true};
  return report;
}
