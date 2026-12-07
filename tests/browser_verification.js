async (page) => {
  // Execute with Playwright MCP browser_run_code_unsafe(filename=...).
  // The application must already be running locally on loopback port 8502.
  const checks = [], errors = [], failedRequests = [];
  const ensure = (condition, message) => { if (!condition) throw new Error(message); };
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  page.on('requestfailed', request => { if (!request.failure()?.errorText.includes('ERR_ABORTED')) failedRequests.push(request.url()); });
  const base = 'http://127.0.0.1:8502';
  const screenshot = async path => {
    try { await page.screenshot({path}); }
    catch(error) { if (!String(error).includes('unknown error, open')) throw error; await page.screenshot({path}); }
  };
  const capture = async filename => {
    await page.locator('main').evaluate(el => { el.scrollTop = 0; });
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    await screenshot(`docs/screenshots/${filename}`);
  };
  const navigate = async label => {
    const expand = page.getByRole('button', {name: 'Expand sidebar', exact:true});
    if (await expand.isVisible()) await expand.click();
    await page.getByRole('link', {name: new RegExp(label)}).first().click();
  };
  const field = name => page.getByRole('spinbutton', {name, exact:true});
  const submit = () => page.getByRole('button', {name:/Run independent predictions/}).click();
  for (const [width,height] of [[1440,900],[1280,800],[390,844],[375,812]]) {
    await page.setViewportSize({width,height});
    await page.goto(base);
    await page.getByRole('heading',{name:'Understand the signal. Inspect the evidence.'}).waitFor({timeout:90000});
    await page.locator('.js-plotly-plot').first().waitFor();
    ensure(!(await page.locator('main').evaluate(el=>el.scrollWidth>el.clientWidth+1)),`Overview overflow at ${width}`);
    checks.push({width,height,page:'Overview',overflow:false});
    if (width===1440) await capture('01_overview.png');
    if (width===390) await capture('06_mobile_view.png');
    for (const [name,title] of [['Predict Machine Failure','Inspect a machine observation'],['Model Performance','Compare the trade-offs'],['About Project','Built on a shared scientific foundation']]) {
      await navigate(name);
      await page.getByRole('heading',{name:title,exact:true}).waitFor({timeout:90000});
      if (width<640) {
        const close=page.getByRole('button',{name:'Collapse sidebar',exact:true});
        if (await close.isVisible()) await close.click();
      }
      if(name==='Predict Machine Failure') {
        await page.getByRole('button',{name:/Run independent predictions/}).waitFor({timeout:90000});
        await page.waitForFunction(()=>document.querySelectorAll('main input[type="number"]').length===5);
        ensure(await page.getByRole('spinbutton').count()===5,'Expected five measurement inputs');
        if(width===1440) {
          await capture('02_prediction_form.png');
          await submit();
          await page.getByRole('heading',{name:'Independent model results',exact:true}).waitFor();
          await page.getByText('Model score',{exact:true}).nth(2).waitFor();
          ensure(await page.getByText('Model score',{exact:true}).count()===3,'Three independent scores expected');
          await page.getByRole('heading',{name:'Independent model results',exact:true}).evaluate(el=>{el.scrollIntoView({block:'start'}); document.querySelector('main').scrollTop-=80;});
          await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
          await screenshot('docs/screenshots/03_prediction_results.png');
          await field('Air temperature [K]').fill('0');
          await submit();
          await page.getByText(/must be positive/).waitFor();
          await field('Air temperature [K]').fill('300.8');
          await field('Process temperature [K]').fill('311.8');
          await field('Rotational speed [rpm]').fill('1417');
          await field('Torque [Nm]').fill('43.4');
          await field('Tool wear [min]').fill('223');
          await page.getByRole('combobox',{name:'Machine type'}).click();
          await page.getByRole('option',{name:'L',exact:true}).click();
          await submit();
          await page.getByText(/Models disagree on this observation/).waitFor();
          await field('Torque [Nm]').fill('100');
          await submit();
          await page.getByText(/Torque.*extrapolating/).waitFor();
          await page.getByRole('button',{name:/Reset observation/}).click();
          await page.waitForFunction(()=>Number(document.querySelector('input[aria-label="Air temperature [K]"]')?.value)===300);
          ensure(Number(await field('Air temperature [K]').inputValue())===300,'Reset must restore initial input');
        } else {
          await submit();
          await page.getByRole('heading',{name:'Independent model results',exact:true}).waitFor();
        }
      }
      if(name==='Model Performance') {
        await page.locator('.js-plotly-plot').nth(2).waitFor();
        const matrixModel=page.getByRole('combobox',{name:'Confusion matrix model'});
        await matrixModel.focus();
        await matrixModel.press('ArrowDown');
        await matrixModel.press('Enter');
        await page.getByText('FN 11',{exact:true}).waitFor();
        if(width===1440) await capture('04_model_performance.png');
      }
      if(name==='About Project' && width===1440) await capture('05_about_project.png');
      const overflow=await page.locator('main').evaluate(el=>el.scrollWidth>el.clientWidth+1);
      ensure(!overflow,`Horizontal overflow: ${name} at ${width}`);
      ensure(await page.locator('[data-testid="stException"]').count()===0,'Unexpected application error');
      checks.push({width,height,page:name,overflow:false});
    }
  }
  await page.keyboard.press('Tab');
  ensure(await page.evaluate(()=>document.activeElement!==document.body),'Keyboard focus must reach an interactive element');
  ensure(errors.length===0,`Browser errors: ${errors.join('; ')}`);
  ensure(failedRequests.length===0,`Failed requests: ${failedRequests.join('; ')}`);
  return {checks,consoleErrors:errors,failedRequests,screenshots:6,keyboardFocus:true};
}
