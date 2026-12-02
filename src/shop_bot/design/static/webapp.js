/* The WebApp and the editor preview render the very same components. */
(() => {
  'use strict';
  const boot = JSON.parse(document.getElementById('sb-bootstrap').textContent);
  let config = boot.config, data = boot.data || {}, page = 'home', platform = detectPlatform(), currentKey = null;
  let token = '', authTimer = null, paymentId = null, selection = null, wallpaperOff = false;
  try{wallpaperOff=localStorage.getItem('sb_wallpaper_off')==='1';}catch{}
  const root = document.getElementById('sb-app'), nav = document.getElementById('sb-nav');
  const h = window.SBIcons.esc, $ = s => document.querySelector(s);
  const t = (key, fallback = '') => config.texts[key] ?? fallback;
  const money = v => new Intl.NumberFormat('ru-RU', {maximumFractionDigits:2}).format(Number(v) || 0) + ' ₽';
  const icon = (name, opts = {}) => window.SBIcons.icon(name, opts);
  const slot = name => {const o = config.icons[name] || {}; return icon(o.name || name, o);};
  const arrow = () => `<span class="sb-chev">${icon('arrow',{size:17})}</span>`;
  const keyById = id => (data.keys || []).find(k => String(k.id) === String(id));
  const heading = (title, description = '', extra = '') => `<header class="sb-page-heading"><div class="sb-between"><h1>${h(title)}</h1>${extra}</div>${description ? `<p>${h(description)}</p>` : ''}</header>`;
  const button = (action, label, classes = '', attrs = '') => `<button type="button" class="sb-button ${classes}" data-action="${action}" ${attrs}>${label}</button>`;
  const empty = (title, desc, name = 'key', extra = '') => `<div class="sb-card sb-empty">${icon(name,{size:36})}<h2>${h(title)}</h2><p>${h(desc)}</p>${extra}</div>`;
  function detectPlatform() {const s=navigator.userAgent;return /Android/i.test(s)?'android':/iPhone|iPad/i.test(s)?'ios':/Mac/i.test(s)?'macos':'windows';}
  function toast(message) {const el=$('#sb-toast');el.textContent=message;el.classList.add('visible');clearTimeout(toast.timer);toast.timer=setTimeout(()=>el.classList.remove('visible'),3500);}
  function mark() {return `<div class="sb-mark"><i class="sb-orbit"></i><i class="sb-orbit"></i><i class="sb-orbit"></i>${config.brand.logo ? `<img class="sb-mark-image" src="${h(config.brand.logo)}" alt="${h(config.brand.title)}">` : `<span class="sb-mark-type">${h(config.brand.title)}</span>`}</div>`;}
  function brand() {return `<header class="sb-brand">${mark()}<h1>${h(config.brand.title)}</h1><div class="sb-label">${h(data.authenticated?t('greeting'):config.brand.subtitle)} ${data.authenticated?h(data.user?.name || ''):''}</div></header>`;}
  function applyTheme() {
    SBIcons.configure(boot.icons,config.custom_icons);
    const e=document.documentElement,s=e.style;
    Object.entries(config.colors).forEach(([k,v])=>s.setProperty('--'+k.replaceAll('_','-'),v));
    Object.entries(config.style).forEach(([k,v])=>{if(k==='font')return;s.setProperty('--'+k.replaceAll('_','-'),v+(['card_opacity','border_opacity','nav_opacity'].includes(k)?'%':'px'));});
    const fonts={system:'Arial, Helvetica, sans-serif',inter:'Inter, Arial, sans-serif',rounded:'"Trebuchet MS", Arial, sans-serif',serif:'Georgia, serif',mono:'"Courier New", monospace',manrope:'Manrope, sans-serif',montserrat:'Montserrat, sans-serif',rubik:'Rubik, sans-serif',nunito:'"Nunito Sans", sans-serif',raleway:'Raleway, sans-serif',oswald:'Oswald, sans-serif',roboto:'Roboto, sans-serif',opensans:'"Open Sans", sans-serif',sourceserif:'"Source Serif 4", serif',robotomono:'"Roboto Mono", monospace'};
    if(['manrope','montserrat','rubik','nunito','raleway','oswald','roboto','opensans','sourceserif','robotomono'].includes(config.style.font)){let sheet=document.getElementById('sb-selected-font');if(!sheet){sheet=document.createElement('link');sheet.id='sb-selected-font';sheet.rel='stylesheet';document.head.appendChild(sheet);}const href='/design-static/fonts/'+config.style.font+'.css?v='+boot.version;if(sheet.getAttribute('href')!==href)sheet.href=href;}
    s.setProperty('--type-scale',config.style.font_size/14);s.setProperty('--font',fonts[config.style.font]);s.setProperty('--speed',config.motion.speed);s.setProperty('--intensity',config.motion.intensity);
    e.dataset.mode=config.mode;e.dataset.motion=config.motion.enabled?'on':'off';e.dataset.iconTrigger=config.motion.icon_trigger;e.dataset.ambient=config.motion.ambient?'on':'off';e.dataset.transition=config.motion.page_transition;
    const bg=config.background;
    $('.sb-grid').hidden=!bg.grid;s.setProperty('--grid-size',bg.grid_size+'px');s.setProperty('--grid-opacity',bg.grid_opacity/100);s.setProperty('--sphere-opacity',bg.sphere_opacity/100);
    document.querySelectorAll('.sb-sphere').forEach(el=>el.hidden=!bg.spheres || wallpaperOff);
    $('.sb-particles').hidden=!bg.particles || wallpaperOff;
    const image=$('.sb-wallpaper');image.style.backgroundImage=bg.type==='image' && bg.image && !wallpaperOff?`url("${bg.image.replace(/["\\\n\r]/g,'')}")`:'none';s.setProperty('--image-opacity',bg.image_opacity/100);
    document.body.style.background=bg.type==='gradient'?`radial-gradient(ellipse at top right,${config.colors.secondary}28,transparent 60%),${bg.color}`:bg.color;
    document.title=config.brand.title;
    let favicon=document.querySelector('link[rel=icon]');if(!favicon){favicon=document.createElement('link');favicon.rel='icon';document.head.appendChild(favicon);}favicon.href=config.brand.icon||config.brand.logo||'/design-static/favicon.svg';
  }
  function home() {
    const keys=data.keys||[], active=keys.filter(k=>k.is_active), ended=keys.filter(k=>!k.is_active), user=data.user||{};
    const block={
      brand:()=>brand(),
      balance:()=>`<section class="sb-card sb-balance sb-between"><div><div class="sb-tiny">${h(t('balance'))}</div><div class="sb-balance-value">${money(user.balance)}</div><div class="sb-tiny" style="margin-top:4px">${h(t('spent'))} ${money(user.spent)}</div></div>${button('topup',icon('plus',{size:19})+h(t('topup')),'sb-button-white')}</section>`,
      keys:()=>`<button class="sb-card sb-summary sb-link-card" data-action="page" data-page="keys"><div class="sb-summary-side"><div class="sb-summary-count">${keys.length}</div><small class="sb-muted">${h(t('key_unit'))}</small></div><div class="sb-grow"><b><i class="sb-dot"></i>${active.length} ${h(t('active'))}</b><span class="sb-muted"> · ${ended.length} ${h(t('expired'))}</span>${ended[0]?`<div class="sb-tiny"><span style="color:var(--danger)">${h(t('expired'))}:</span> ${h(ended[0].name)}</div>`:''}<div class="sb-progress"><i style="width:${keys.length?active.length/keys.length*100:0}%"></i></div></div>${arrow()}</button>`,
      connect:()=>`<button class="sb-connect" data-action="connect">${slot('connect')}<div class="sb-grow"><b>${h(t('connect'))}</b><small>${h(t('connect_description'))}</small></div>${icon('arrow')}</button>`,
      offer:()=>offer(),
      servers:()=>`<button class="sb-card sb-server sb-between sb-link-card" data-action="servers"><span class="sb-icon-disc">${slot('servers')}</span><span class="sb-grow"><b>${h(t('server_status'))}</b><small class="sb-tiny" style="display:block">${h(data.servers?.length ? `${data.servers.length} ${t('server_count','серверов')}` : t('server_details','Посмотреть доступные локации'))}</small></span>${arrow()}</button>`,
      actions:()=>`<div class="sb-actions">${[['buy','buy',data.min_price?`${t('from')} ${money(data.min_price)}`:t('choose_term')],['renew','renew',active[0]?.name||t('subscriptions')],['devices','devices',t('devices_description')],['support','support',t('support_description')]].map(([action,label,desc])=>`<button class="sb-action" data-action="${action}"><span class="sb-action-icon sb-action-${action} ${config.icons[action]?.background===false?'plain':''}">${slot(action)}</span><span class="sb-grow"><b>${h(t(label))}</b><small>${h(desc)}</small></span></button>`).join('')}</div>`,
      security:()=>`<div class="sb-security">${icon('shield',{size:13})}${h(t('security'))}</div>`
    };
    return config.blocks.filter(b=>b.enabled&&b.id!=='servers').map(b=>block[b.id]()).join('')+(config.links.wheel?`<button class="sb-wheel-button" data-action="wheel">${slot('wheel')}<span><b>${h(t('wheel'))}</b></span></button>`:'');
  }
  function offer() {
    const o=config.offer;
    return `<section class="sb-offer"><div class="sb-between"><span class="sb-offer-badge">${icon('flame',{size:12})} ${h(o.badge)}</span>${o.ends_at?`<span class="sb-offer-badge" data-countdown="${h(o.ends_at)}"></span>`:''}</div><div class="sb-offer-main"><span class="sb-offer-flame">${icon('flame',{size:32,effect:'pulse'})}</span><div><h3>${h(o.title)}</h3><div class="sb-offer-price"><small>${h(o.description)}</small> ${o.price?`<strong>${h(o.price)}</strong> <s>${h(o.old_price)}</s> ${o.discount?`<span class="sb-badge">${h(o.discount)}</span>`:''}`:''}</div></div><button class="sb-offer-arrow" data-action="offer" aria-label="${h(o.button)}">${icon('arrow')}</button></div></section>`;
  }
  function keysPage() {
    const rows=data.keys||[];
    return heading(t('keys'),'',button('buy',icon('card',{size:16})+h(t('buy')),'sb-button-sm'))+(rows.length?`<div class="sb-keys-grid">${rows.map(k=>`<button class="sb-card sb-key-card ${k.is_active?'':'sb-key-expired'}" data-action="key" data-id="${h(k.id)}"><div class="sb-between sb-full"><small style="color:${k.is_active?'var(--success)':'var(--muted)'}"><i class="sb-dot ${k.is_active?'':'sb-dot-danger'}"></i>${h(k.is_active?t('active'):t('ended'))}</small>${arrow()}</div><b>${h(k.name)}</b>${k.is_active?`<strong>${h(k.days_left)} <small>${h(t('days'))}</small></strong>`:`<b style="margin-top:18px">${h(t('renew'))} →</b>`}<footer>${h(k.is_active?t('until','до')+' '+k.expires+' · ':'')}${h(k.devices)} ${h(t('device_short','устр.'))}</footer></button>`).join('')}</div>`:empty(t('no_keys'),t('no_keys_description'),'key',button('buy',h(t('buy')),'sb-button-white')));
  }
  function plansPage() {
    return heading(config.headings.plans_title,t('new_key_description'))+((data.hosts||[]).length?(data.hosts||[]).map(host=>`<button class="sb-card sb-plan-group" data-action="host" data-host="${h(host.name)}"><div class="sb-between"><h2>${h(host.name)}</h2><small class="sb-muted">${h(t('from'))} ${money(Math.min(...host.plans.map(p=>p.price)))}</small></div>${host.description?`<p>${h(host.description)}</p>`:''}<footer>${h(t('choose_term'))} ${icon('arrow',{size:16})}</footer></button>`).join(''):empty(t('no_plans'),t('no_plans_description'),'card'));
  }
  function helpPage() {
    return heading(config.headings.help_title,t('support_intro'))+(config.links.support?`<a class="sb-button sb-full" href="${h(config.links.support)}" target="_blank" rel="noopener noreferrer">${h(t('external_support','Написать в Telegram'))}</a>`:'')+button('new-ticket',icon('edit',{size:19})+h(t('new_ticket')),'sb-button-white sb-full')+`<div id="sb-ticket-area">${empty(t('no_tickets'),t('no_tickets_description'),'chat')}</div>`;
  }
  function menuRow(action,label,desc,name,extra='') {return `<button class="sb-menu-row" data-action="${action}" ${extra}><span class="sb-menu-icon">${slot(({wallet:'balance',refresh:'renew',chat:'support',server:'servers',image:'wallpapers'})[name]||name)}</span><span class="sb-grow"><b>${h(label)}</b><small>${h(desc)}</small></span>${arrow()}</button>`;}
  function profilePage() {
    const u=data.user||{};
    return heading(config.headings.profile_title)+`<div data-ui-account><div class="sb-card sb-row" style="padding:10px 12px"><span class="sb-avatar">${h((u.name||u.username||'U')[0].toUpperCase())}</span><small class="sb-muted">${h(u.username?'@'+u.username:u.name)} · ID ${h(u.id)}</small></div></div><section class="sb-card sb-invite"><h2>${h(t('invite'))}</h2><small class="sb-muted">${h(t('invite_description'))}</small><div class="sb-invite-amount">${money(u.referral_earned)}</div><p class="sb-muted">${h(t('referral_earned'))}</p><div class="sb-progress"><i style="width:${u.referrals?100:0}%;background:linear-gradient(90deg,#ffb35a,#ff7b44)"></i></div><div class="sb-tiny" style="margin-top:6px">${h(t('referral_count'))}: ${h(u.referrals||0)}</div><div class="sb-invite-actions">${button('share',icon('send',{size:18})+h(t('share')),'sb-button-white')}${button('referral',icon('link',{size:18})+h(t('copy_link')))}</div></section><section class="sb-card sb-menu-card">${menuRow('topup',t('balance'),money(u.balance),'wallet')}${menuRow('page',t('subscriptions'),t('subscriptions_description'),'refresh','data-page="keys"')}${menuRow('support',t('support'),t('tickets_description'),'chat')}</section><section class="sb-card sb-menu-card">${menuRow('wallpaper',t('wallpapers'),wallpaperOff?t('wallpapers_off'):t('wallpapers_on'),'image')}</section><div class="sb-legal">${legalLinks()}</div>${button('logout',icon('logout',{size:16})+h(t('logout')),'sb-button-sm')}`;
  }
  function legalLinks() {return [['terms',t('terms','Условия')],['privacy',t('privacy','Конфиденциальность')]].map(([k,label])=>{const url=config.links[k]||data[k+'_url'];return url?`<a href="${h(url)}" target="_blank" rel="noopener noreferrer">${h(label)}</a>`:'';}).join('');}
  function render() {
    applyTheme();
    if(!data.authenticated) {renderLogin();nav.hidden=true;return;}
    nav.hidden=false;
    const screens={home,keys:keysPage,plans:plansPage,help:helpPage,profile:profilePage};
    window.ShopUI?.cleanup(root);
    root.innerHTML=`<div class="sb-page" data-screen="${page}">${(screens[page]||home)()}</div>`;
    nav.innerHTML=config.navigation.filter(n=>n.enabled).map(n=>`<button type="button" data-action="page" data-page="${n.id}" aria-label="${h(n.label)}" ${page===n.id?'aria-current="page"':''}>${slot(n.id)}<span>${h(n.label)}</span></button>`).join('');
    if(page==='help'&&!boot.preview) loadTickets();
    root.querySelectorAll('.sb-mark-image').forEach(img=>img.addEventListener('error',()=>{const fallback=document.createElement('span');fallback.className='sb-mark-type';fallback.textContent=config.brand.title;img.replaceWith(fallback);},{once:true}));
    updateCountdowns();
    window.ShopContext={config,data,page,preview:boot.preview,wallpaperOff};window.ShopUI?.enhance(window.ShopContext);
  }
  function go(next) {page=next;closeModal();render();window.scrollTo({top:0,behavior:'instant'});window.Telegram?.WebApp?.HapticFeedback?.selectionChanged();}
  let previousFocus;
  function modal(title, content) {window.ShopUI?.cleanup($('#sb-modal-root'));if(!$('.sb-modal'))previousFocus=document.activeElement;$('#sb-modal-root').innerHTML=`<div class="sb-overlay"><section class="sb-modal" role="dialog" aria-modal="true" aria-label="${h(title)}" tabindex="-1"><header class="sb-between"><h2>${h(title)}</h2><button class="sb-modal-close" data-action="close" aria-label="${h(t('close','Закрыть'))}">${icon('close',{size:18})}</button></header><div class="sb-modal-content">${content}</div></section></div>`;$('.sb-modal').focus();document.body.style.overflow='hidden';}
  function closeModal() {window.ShopUI?.cleanup($('#sb-modal-root'));$('#sb-modal-root').replaceChildren();document.body.style.overflow='';previousFocus?.focus?.();}
  function connect(key=null) {currentKey=key||currentKey||(data.keys||[]).find(k=>k.is_active);modal(config.headings.connection_title,`<p class="sb-muted">${h(config.headings.connection_description)}</p><div class="sb-tabs">${['ios','android','windows','macos'].map(p=>`<button data-action="platform" data-platform="${p}" class="${platform===p?'active':''}">${{ios:'iOS',android:'Android',windows:'Windows',macos:'macOS'}[p]}</button>`).join('')}</div>${config.apps.filter(a=>a.enabled&&a.platforms.includes(platform)).map(a=>`<article class="sb-client">${icon(a.icon,{size:28})}<div class="sb-grow"><div class="sb-between"><h3>${h(a.name)}</h3>${a.recommended?`<small class="sb-badge">${h(t('recommended','Рекомендуем'))}</small>`:''}</div><small class="sb-muted">${h(a.description)}</small><div class="sb-client-actions">${a.url?`<a href="${h(a.url)}" class="sb-button sb-button-sm" target="_blank" rel="noopener noreferrer">${h(t('install'))}</a>`:''}${button('import-app',h(t('import')),'sb-button-primary sb-button-sm',`data-app="${h(a.id)}"`)}</div></div></article>`).join('')||`<p class="sb-muted">${h(t('no_apps','Для этой платформы приложения пока не добавлены.'))}</p>`}${currentKey?button('copy-key',icon('copy',{size:17})+h(t('copy_subscription')),'sb-full',`data-id="${h(currentKey.id)}"`):button('buy',h(t('buy')),'sb-button-white sb-full')}`);}
  function showKey(k) {currentKey=k;modal(config.headings.key_title,`<div class="sb-between"><h3>${h(k.name)}</h3><span style="color:${k.is_active?'var(--success)':'var(--danger)'}">${h(k.is_active?t('active'):t('ended'))}</span></div><div class="sb-row"><div class="sb-metric"><small class="sb-muted">${h(t('remaining'))}</small><div><strong>${h(k.days_left)}</strong> ${h(t('days'))}</div></div><div class="sb-metric"><small class="sb-muted">${h(t('devices'))}</small><div><strong>${h(k.devices)}</strong></div></div></div><div class="sb-card"><small class="sb-muted">${h(t('traffic'))}</small><p>${h(k.traffic)}</p></div>${button('connect',slot('connect')+h(t('connect')),'sb-button-white sb-full',`data-id="${h(k.id)}"`)}${button('renew-key',slot('renew')+h(t('renew')),'sb-full',`data-id="${h(k.id)}"`)}${button('devices-key',slot('devices')+h(t('devices')),'sb-full',`data-id="${h(k.id)}"`)}${button('comment',icon('edit',{size:17})+h(t('rename','Название ключа')),'sb-full',`data-id="${h(k.id)}"`)}${button('pin',icon('key',{size:17})+h(k.is_pinned?t('unpin','Открепить'):t('pin','Закрепить')),'sb-full',`data-id="${h(k.id)}"`)}${button('copy-key',h(t('copy_subscription')),'sb-full',`data-id="${h(k.id)}"`)}`);}
  function chooseKey(action) {const rows=data.keys||[];if(!rows.length){go('plans');return;}modal(t(action==='renew'?'renew':'devices'),rows.map(k=>button(action==='renew'?'renew-key':'devices-key',h(k.name)+arrow(),'sb-full',`data-id="${h(k.id)}"`)).join(''));}
  function showHost(host,key=null) {selection={host,key};modal(host.name,`<p class="sb-muted">${h(host.description||'')}</p>${host.plans.map(p=>`<button class="sb-card sb-between sb-link-card" data-action="plan" data-plan="${h(p.id)}"><span><b>${h(p.name)}</b><small class="sb-muted" style="display:block">${h(p.days)} ${h(t('days'))}</small></span><b>${money(p.price)}</b>${arrow()}</button>`).join('')}`);}
  async function choosePlan(plan) {
    selection.plan=plan;
    const result=boot.preview?{methods:[{id:'balance',name:t('balance')}] }:await api('/api/payment-methods',{user_id:data.user.id});
    const tiers=boot.preview?{}:await api('/api/device-tiers',{host_name:selection.host.name,key_id:selection.key?.id||null,plan_id:plan.id});
    selection.tiers=tiers;
    const methodList=result.methods||[];
    const choices=(tiers.tiers||[]).length?`<label class="sb-field">${h(t('devices'))}<select class="sb-input" id="sb-device-tier"><option value="">${h(t('base_tier','Базовый лимит'))}</option>${tiers.tiers.map((r,i)=>`<option value="${i}">${h(r.device_count)} · +${money(Math.max(0,r.device_count-(tiers.base_device_count||1))*r.price*plan.days/30)} / ${h(plan.days)} ${h(t('days'))}</option>`).join('')}</select></label>`:'';
    const trafficChoices=(tiers.traffic_tiers||[]).length && !(selection.key?tiers.traffic_no_choice_renew:tiers.traffic_no_choice_buy)?`<label class="sb-field">${h(t('traffic'))}<select class="sb-input" id="sb-traffic-tier"><option value="">${h(t('base_tier','Базовый лимит'))}</option>${tiers.traffic_tiers.map((r,i)=>`<option value="${i}">${h(r.traffic_gb)} GB · +${money(r.price*plan.days/30)} / ${h(plan.days)} ${h(t('days'))}</option>`).join('')}</select></label>`:'';
    modal(t('payment'),`<div class="sb-card sb-between"><span>${h(plan.name)}</span><strong id="sb-plan-price">${money(plan.price)}</strong></div>${choices}${trafficChoices}<div class="sb-row"><input class="sb-input" id="sb-promo" placeholder="${h(t('promo'))}" maxlength="100">${button('promo',h(t('apply')),'sb-button-sm')}</div><div id="sb-promo-status" class="sb-tiny"></div>${methodList.map(m=>button('pay',h(m.name||m.label||m.id),'sb-full',`data-method="${h(m.id)}"`)).join('')||`<p class="sb-muted">${h(t('no_payments','Способы оплаты пока не настроены. Обратитесь в поддержку.'))}</p>`}`);
    if(window.ShopUI)window.ShopUI.checkout($('.sb-modal-content'),{plan,host:selection.host.name,tiers:{...tiers,hideTraffic:selection.key?tiers.traffic_no_choice_renew:tiers.traffic_no_choice_buy},methods:methodList,labels:config.texts,preview:!!boot.preview,onPay:async method=>{if(boot.preview){toast(t('preview_action','Предпросмотр: платежи отключены'));return;}await pay(method);},onPromo:async code=>{if(boot.preview)return {message:'Предпросмотр: проверка промокода доступна после публикации'};return api('/api/apply-promo',{user_id:data.user.id,promo_code:code,plan_id:plan.id,price:plan.price});}});
  }
  async function pay(method) {
    const device=selection.tiers?.tiers?.[Number($('#sb-device-tier')?.value)];
    const traffic=selection.tiers?.traffic_tiers?.[Number($('#sb-traffic-tier')?.value)];
    const r=await api('/api/create-payment',{user_id:data.user.id,plan_id:selection.plan.id,host_name:selection.host.name,action:selection.key?'extend':'new',key_id:selection.key?.id||null,payment_method:method,promo_code:$('#sb-promo')?.value||null,tier_device_count:$('#sb-device-tier')?.value?device?.device_count:null,tier_price:$('#sb-device-tier')?.value?Math.max(0,(device?.device_count||0)-(selection.tiers.base_device_count||1))*(device?.price||0):0,traffic_tier_id:$('#sb-traffic-tier')?.value?traffic?.tier_id:null,traffic_price:$('#sb-traffic-tier')?.value?traffic?.price||0:0});
    if(r.paid){await refresh();showReceipt(r);return;}
    paymentId=r.payment_id;selection.paymentId=paymentId;
    if(r.payment_url && !/^(https:\/\/|tg:\/\/)/.test(r.payment_url))throw new Error(t('error'));
    if(r.payment_url) openLink(r.payment_url);
    modal(t('payment'),`<p class="sb-muted">${h(r.message||t('invoice_created','Счёт создан. Завершите оплату и вернитесь сюда.'))}</p>${r.payment_url?`<a href="${h(r.payment_url)}" class="sb-button sb-button-white" target="_blank" rel="noopener noreferrer">${h(t('pay'))}</a>`:''}${paymentId?button('check-payment',h(t('payment_check')),'sb-full'):''}`);
    if(window.ShopUI)window.ShopUI.transfer($('.sb-modal-content'),{labels:config.texts,id:paymentId?String(paymentId):undefined,url:r.payment_url,message:r.message||t('invoice_created'),onOpen:()=>openLink(r.payment_url),onCheck:async()=>{const result=await api('/api/check-payment',{payment_id:paymentId});if(result.paid){await refresh();showReceipt(result);}return !!result.paid;}});
  }
  function showReceipt(result) {
    modal(t('payment_success','Оплата подтверждена'),`<p>${h(t('payment_success','Оплата подтверждена'))}</p>${button('close',h(t('close','Закрыть')),'sb-full')}`);
    if(window.ShopUI)window.ShopUI.receipt($('.sb-modal-content'),{labels:config.texts,receipt:{merchant:config.brand.title,order:(result.payment_id||selection?.paymentId)?String(result.payment_id||selection.paymentId):undefined,item:selection?.plan?.name||t('subscriptions'),amount:typeof result.amount==='number'?result.amount:undefined,date:new Date().toLocaleString('ru-RU'),paid:true}});
  }
  async function devices(k) {
    if(!k)return;currentKey=k;
    modal(t('devices'),`<p class="sb-muted" role="status">${h(t('loading'))}</p>`);
    const node=$('.sb-modal-content');
    const fetchDevices=async()=>boot.preview?{devices:[]}:api('/api/key/devices',{user_id:data.user.id,key_id:k.id});
    async function update(){
      const r=await fetchDevices();if(!node.isConnected)return;
      const rows=Array.isArray(r.devices)?r.devices:[];
      k.devices=String(k.devices||'0').replace(/^\d+/,String(rows.length));
      if(window.ShopUI){window.ShopUI.devices(node,{labels:config.texts,devices:rows,label:t('devices'),empty:t('empty_devices'),onRefresh:update,onDelete:async deviceId=>{await api('/api/key/device/delete',{user_id:data.user.id,key_id:k.id,device_id:deviceId});await update();},onConnect:()=>connect(k)});return;}
      node.innerHTML=rows.map(d=>`<div class="sb-card sb-between"><span><b>${h(d.deviceModel||d.device_model||d.platform||t('devices'))}</b><small class="sb-muted" style="display:block">${h(d.osVersion||d.os_version||'')}</small></span>${(d.hwid||d.deviceId||d.device_id)?button('delete-device',h(t('delete','Удалить')),'sb-button-sm',`data-device="${h(d.hwid||d.deviceId||d.device_id)}"`):''}</div>`).join('')||empty(t('empty_devices'),t('connect_description'),'devices',button('connect',h(t('connect')),'sb-button-white',`data-id="${h(k.id)}"`));
    }
    try{await update();}catch(e){if(node.isConnected)node.innerHTML=`<p class="sb-error" role="alert">${h(e.message)}</p>${button('devices-key',h(t('retry','Повторить')),'sb-full',`data-id="${h(k.id)}"`)}`;}
  }
  async function loadTickets() {try{const r=await api('/api/support/status',{user_id:data.user.id});if(page!=='help'||!$('#sb-ticket-area'))return;if(r.has_ticket)$('#sb-ticket-area').innerHTML=`<button class="sb-card sb-between sb-link-card" data-action="ticket" data-id="${h(r.ticket_id)}"><span><b>${h(r.subject)}</b><small class="sb-muted" style="display:block">${h(t('ticket_open','Открытое обращение'))}</small></span>${arrow()}</button>`;}catch(e){if($('#sb-ticket-area'))$('#sb-ticket-area').innerHTML=`<p class="sb-error">${h(e.message)}</p>`;}}
  async function ticket() {const r=await api('/api/support/status',{user_id:data.user.id});if(!r.has_ticket){toast(t('no_tickets'));return;}modal(r.subject,`<div class="sb-ticket-messages">${(r.messages||[]).map(m=>`<div class="sb-message ${m.sender==='user'?'own':''}">${h(m.content)}</div>`).join('')}</div><form id="sb-message-form" class="sb-stack" data-ticket="${h(r.ticket_id)}"><textarea class="sb-input" name="message" required maxlength="3000" placeholder="${h(t('message_placeholder'))}"></textarea><button class="sb-button sb-button-white">${h(t('send_message'))}</button></form>${button('close-ticket',h(t('close_ticket','Закрыть обращение')),'sb-button-sm',`data-id="${h(r.ticket_id)}"`)}`);}
  function renderLogin() {window.ShopUI?.cleanup(root);root.innerHTML=`<section class="sb-login">${brand()}<h1>${h(t('login_title'))}</h1><p>Откройте приложение из Telegram — вход выполняется автоматически.</p>${button('login-tg',icon('send',{size:20})+h(t('login_telegram')),'sb-button-white sb-full')}<p id="sb-auth-error" class="sb-error" role="alert"></p><div class="sb-legal">${legalLinks()}</div></section>`;}
  function loading() {applyTheme();nav.hidden=true;root.innerHTML=`<section class="sb-login sb-session-loading">${brand()}<p role="status">${h(t('loading'))}</p></section>`;}
  async function api(path,payload,method) {const response=await fetch(path,{method:method||(payload===undefined?'GET':'POST'),credentials:'same-origin',headers:{'Content-Type':'application/json',...(token?{'X-WebApp-Token':token}:{})},...(payload===undefined?{}:{body:JSON.stringify(payload)})});let r;try{r=await response.json();}catch{throw new Error(t('error'));}if(!response.ok||r.ok===false){const e=new Error(r.error||t('error'));e.status=response.status;throw e;}return r;}
  function openLink(url) {if(!url)return;let parsed;try{parsed=new URL(url);}catch{toast(t('no_link','Ссылка пока недоступна'));return;}if(!['https:','tg:','happ:','hiddify:','v2rayng:','v2raytun:','streisand:','sing-box:','clash:','clash-verge:','shadowrocket:'].includes(parsed.protocol)){toast(t('no_link','Ссылка пока недоступна'));return;}if(!['https:','tg:'].includes(parsed.protocol)){window.location.href=url;return;}if(/^https:\/\/t\.me\//.test(url)&&window.Telegram?.WebApp?.openTelegramLink)Telegram.WebApp.openTelegramLink(url);else if(/^https:\/\//.test(url)&&window.Telegram?.WebApp?.openLink)Telegram.WebApp.openLink(url);else window.open(url,'_blank','noopener,noreferrer');}
  async function copy(value) {if(!value){toast(t('no_link','Ссылка пока недоступна'));return;}try{await navigator.clipboard.writeText(value);toast(t('copied'));}catch{modal(t('copy_link'),`<p class="sb-key-url">${h(value)}</p>`);}}
  let authPending=null,statsTimer=null;
  function saveToken(value) {token=value;try{if(value)localStorage.setItem('sb_session',value);else localStorage.removeItem('sb_session');}catch{} }
  function acceptSession(r) {saveToken(r.token);data=r.data;config=r.config;render();history.replaceState(null,'','/'+location.hash);closeModal();clearInterval(authTimer);clearTimeout(statsTimer);statsTimer=setTimeout(updateStats,1200);}
  async function updateStats() {try{const r=await api('/design-api/stats');if(JSON.stringify(data.keys)===JSON.stringify(r.keys))return;data.keys=r.keys;if(['home','keys'].includes(page)&&!$('.sb-modal'))render();}catch{} }
  async function refresh() {if(boot.preview)return;const r=await api('/design-api/state');if(!r.data)throw new Error(t('error'));data=r.data;config=r.config;render();}
  async function authenticate(value) {const r=await api('/design-api/session',{token:value});acceptSession(r);}
  async function pollAuth(challenge) {if(authPending)return;authPending=(async()=>{try{const v=await api('/api/auth/check-token/'+encodeURIComponent(challenge));if(v.authorized&&v.token)await authenticate(v.token);}catch(e){toast(e.message);}finally{authPending=null;}})();await authPending;}
  async function telegramLogin() {
    if(window.Telegram?.WebApp?.initData){acceptSession(await api('/design-api/session',{init_data:Telegram.WebApp.initData}));return;}
    const r=await api('/api/auth/request-token');
    modal(t('login_telegram'),`<p class="sb-muted">${h(t('telegram_confirm'))}</p><a class="sb-button sb-button-white" href="${h(r.auth_url)}">${h(t('open_telegram'))}</a>`);
    clearInterval(authTimer);let attempts=0;authTimer=setInterval(()=>{if(++attempts>150){clearInterval(authTimer);toast(t('auth_timeout'));return;}if(!document.hidden)pollAuth(r.token);},1000);
    const resume=()=>{if(!document.hidden)pollAuth(r.token);};document.addEventListener('visibilitychange',resume,{signal:AbortSignal.timeout(150000)});window.addEventListener('focus',resume,{signal:AbortSignal.timeout(150000)});
  }
  async function startSession() {
    window.Telegram?.WebApp?.ready?.();window.Telegram?.WebApp?.expand?.();if(boot.fullscreen&&window.Telegram?.WebApp?.isVersionAtLeast?.('8.0'))window.Telegram.WebApp.requestFullscreen?.();
    try {
      // Signed Telegram identity takes precedence over a browser's old account.
      if(window.Telegram?.WebApp?.initData){try{await telegramLogin();return;}catch(e){if(e.status!==401)throw e;}}
      let stored='';try{stored=localStorage.getItem('sb_session')||'';}catch{}
      const params=new URLSearchParams(location.search),pathToken=location.pathname.startsWith('/token=')?decodeURIComponent(location.pathname.slice(7)):'';
      const value=params.get('token')||pathToken||stored;
      try{const r=value?await api('/design-api/session',{token:value}):await api('/design-api/session');acceptSession(r);return;}
      catch(e){if(e.status!==401)throw e;if(value){saveToken('');try{acceptSession(await api('/design-api/session'));return;}catch(cookieError){if(cookieError.status!==401)throw cookieError;}}}
      data={authenticated:false};render();
    }catch(e){
      // A temporary API/network failure must never erase a working session.
      if(!data.authenticated){render();const el=$('#sb-auth-error');if(el)el.textContent=e.message;}
      else toast(e.message);
    }
  }
  async function act(el) {
    const action=el.dataset.action,id=el.dataset.id;
    const mutations=['pay','promo','delete-device','pin','check-payment','login-tg','new-ticket','close-ticket','logout','share','referral','import-app','wheel'];
    if(boot.preview&&mutations.includes(action)){toast(t('preview_action','Предпросмотр: действие доступно в опубликованном WebApp'));return;}
    if(action==='page')go(el.dataset.page);
    else if(action==='close')closeModal();
    else if(action==='buy')go('plans');
    else if(action==='key')showKey(keyById(id));
    else if(action==='connect')connect(id?keyById(id):null);
    else if(action==='platform'){platform=el.dataset.platform;connect();}
    else if(action==='import-app'){const app=config.apps.find(a=>a.id===el.dataset.app);if(!currentKey?.url){go('plans');return;}openLink(app.scheme.replace('{url}',currentKey.url).replace('{encoded_url}',encodeURIComponent(currentKey.url)));}
    else if(action==='copy-key')await copy(keyById(id)?.url);
    else if(action==='renew'||action==='devices')chooseKey(action);
    else if(action==='renew-key'){const k=keyById(id),host=data.hosts.find(host=>host.name===k.host);host?showHost(host,k):toast(t('renew_unavailable','Тариф для продления пока недоступен. Обратитесь в поддержку.'));}
    else if(action==='devices-key')await devices(keyById(id));
    else if(action==='host')showHost(data.hosts.find(host=>host.name===el.dataset.host));
    else if(action==='plan')await choosePlan(selection.host.plans.find(p=>String(p.id)===el.dataset.plan));
    else if(action==='pay')await pay(el.dataset.method);
    else if(action==='promo'){const r=await api('/api/apply-promo',{user_id:data.user.id,promo_code:$('#sb-promo').value,plan_id:selection.plan.id,price:selection.plan.price});if(r.new_price!==undefined)$('#sb-plan-price').textContent=money(r.new_price);$('#sb-promo-status').textContent=r.message||t('promo_applied','Промокод применён');}
    else if(action==='check-payment'){const r=await api('/api/check-payment',{payment_id:paymentId});if(r.paid){await refresh();showReceipt(r);}toast(r.paid?t('payment_success','Оплата подтверждена'):t('payment_pending','Оплата ещё не поступила'));}
    else if(action==='pin'){const k=keyById(id);await api('/api/key/pin',{user_id:data.user.id,key_id:k.id,pinned:!k.is_pinned});closeModal();await refresh();}
    else if(action==='comment'){const k=keyById(id);modal(t('rename','Название ключа'),`<form id="sb-comment-form" class="sb-stack" data-key="${h(k.id)}"><input class="sb-input" name="comment" maxlength="20" value="${h(k.comment||'')}" placeholder="${h(t('rename','Название ключа'))}"><button class="sb-button sb-button-white">${h(t('save'))}</button></form>`);}
    else if(action==='delete-device'){await api('/api/key/device/delete',{user_id:data.user.id,key_id:currentKey.id,device_id:el.dataset.device,host_name:currentKey.host});await devices(currentKey);}
    else if(action==='support')go('help');
    else if(action==='new-ticket')modal(t('new_ticket'),`<form id="sb-ticket-form" class="sb-stack"><label class="sb-field">${h(t('ticket_subject','Тема обращения'))}<input class="sb-input" name="subject" required maxlength="150"></label><button class="sb-button sb-button-white">${h(t('new_ticket'))}</button></form>`);
    else if(action==='ticket')await ticket();
    else if(action==='close-ticket'){await api('/api/support/close',{user_id:data.user.id,ticket_id:Number(id)});closeModal();await loadTickets();}
    else if(action==='referral')await copy(data.referral_url);
    else if(action==='share'){if(data.referral_url)openLink('https://t.me/share/url?url='+encodeURIComponent(data.referral_url)+'&text='+encodeURIComponent(config.brand.title));else toast(t('no_link','Ссылка пока недоступна'));}
    else if(action==='wallpaper'){wallpaperOff=!wallpaperOff;try{localStorage.setItem('sb_wallpaper_off',wallpaperOff?'1':'0');}catch{}render();}
    else if(action==='servers'){const hosts=data.servers?.length?data.servers:data.hosts||[];modal(config.headings.servers_title,hosts.length?hosts.map(host=>`<div class="sb-card sb-row">${slot('servers')}<span><b>${h((host.flag?host.flag+' ':'')+host.name)}</b><small class="sb-muted" style="display:block">${h(host.description||t('server_available','Локация в списке подключений'))}</small></span></div>`).join(''):empty(t('servers_empty','Локации пока не добавлены'),t('servers_empty_description','Список появится после настройки серверов.'),'server'));}
    else if(action==='topup'){const botUrl=data.bot_url||data.support_url;modal(t('topup'),`<div class="sb-balance-value">${money(data.user?.balance)}</div><p class="sb-muted">${h(t('topup_bot_description','Пополните баланс через меню Telegram-бота. Средства появятся здесь после подтверждения платежа.'))}</p>${botUrl?`<a class="sb-button sb-button-white" href="${h(botUrl)}" target="_blank" rel="noopener noreferrer">${h(t('open_telegram','Открыть Telegram'))}</a>`:''}`);}
    else if(action==='offer'){const host=data.hosts.find(host=>host.plans.some(p=>p.id===config.offer.plan_id));if(host){selection={host,key:null};await choosePlan(host.plans.find(p=>p.id===config.offer.plan_id));}else go('plans');}
    else if(action==='wheel')openLink(config.links.wheel);
    else if(action==='reset-password')modal(t('reset_password','Восстановление пароля'),`<form id="sb-reset-request" class="sb-stack"><label class="sb-field">${h(t('email_label','Email'))}<input class="sb-input" type="email" name="email" autocomplete="email" required maxlength="254"></label><button class="sb-button sb-button-white">${h(t('request_code','Получить код'))}</button></form>`);
    else if(action==='login-tg')await telegramLogin();
    else if(action==='logout'){await api('/design-api/session',undefined,'DELETE');saveToken('');data={authenticated:false};closeModal();render();}
  }
  document.addEventListener('click',async e=>{if(e.target.classList.contains('sb-overlay')){closeModal();return;}const el=e.target.closest('[data-action]');if(!el)return;e.preventDefault();if(el.disabled)return;el.disabled=true;try{await act(el);}catch(error){toast(error.message||t('error'));}finally{if(el.isConnected)el.disabled=false;}});
  document.addEventListener('submit',async e=>{const f=e.target;if(!f.id?.startsWith('sb-'))return;e.preventDefault();if(boot.preview){toast(t('preview_action','Предпросмотр: действие доступно в опубликованном WebApp'));return;}const b=e.submitter;if(b)b.disabled=true;try{const form=new FormData(f);
    if(f.id==='sb-reset-request'){const email=form.get('email');const r=await api('/api/auth/email/reset/request',{email});modal(t('reset_password','Восстановление пароля'),`<p class="sb-muted">${h(r.message||t('reset_instructions','Введите полученный код и новый пароль.'))}</p><form id="sb-reset-verify" class="sb-stack"><input type="hidden" name="email" value="${h(email)}"><label class="sb-field">${h(t('confirmation_code','Код подтверждения'))}<input class="sb-input" name="code" autocomplete="one-time-code" inputmode="numeric" required maxlength="12"></label><label class="sb-field">${h(t('new_password','Новый пароль'))}<input class="sb-input" type="password" name="new_password" autocomplete="new-password" required minlength="5" maxlength="200"></label><button class="sb-button sb-button-white">${h(t('save'))}</button></form>`);}
    if(f.id==='sb-reset-verify'){await api('/api/auth/email/reset/verify',{email:form.get('email'),code:form.get('code'),new_password:form.get('new_password')});closeModal();toast(t('password_updated','Пароль обновлён. Теперь можно войти.'));}
    if(f.id==='sb-email-form'){const r=await api('/api/auth/email/'+(e.submitter?.value||'login'),{email:form.get('email'),password:form.get('password')});await authenticate(r.token);}
    if(f.id==='sb-ticket-form'){await api('/api/support/create',{user_id:data.user.id,subject:form.get('subject')});await ticket();}
    if(f.id==='sb-message-form'){await api('/api/support/send',{user_id:data.user.id,ticket_id:Number(f.dataset.ticket),message:form.get('message')});await ticket();}
    if(f.id==='sb-comment-form'){await api('/api/key/comment',{user_id:data.user.id,key_id:Number(f.dataset.key),comment:form.get('comment')});closeModal();await refresh();}
  }catch(error){if(f.id==='sb-email-form')$('#sb-auth-error').textContent=error.message;else toast(error.message);}finally{if(b?.isConnected)b.disabled=false;}});
  document.addEventListener('keydown',e=>{if(e.key==='Escape')closeModal();if(e.key==='Tab'&&$('.sb-modal')){const nodes=[...$('.sb-modal').querySelectorAll('button,a,input,select,textarea')].filter(n=>!n.disabled),first=nodes[0],last=nodes.at(-1);if(e.shiftKey&&document.activeElement===first){e.preventDefault();last?.focus();}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first?.focus();}}});
  function updateCountdowns(){document.querySelectorAll('[data-countdown]').forEach(el=>{const end=Date.parse(el.dataset.countdown);if(!Number.isFinite(end)){el.textContent='—';return;}const seconds=Math.max(0,Math.floor((end-Date.now())/1000));el.textContent=`${Math.floor(seconds/86400)} ${t('day_short','д.')} ${String(Math.floor(seconds/3600)%24).padStart(2,'0')}:${String(Math.floor(seconds/60)%60).padStart(2,'0')}:${String(seconds%60).padStart(2,'0')}`;});}
  if(boot.preview){window.addEventListener('message',e=>{if(e.source!==window.parent||e.origin!==location.origin)return;if(e.data?.type==='design:apply'&&e.data.config){config=e.data.config;render();}if(e.data?.type==='design:screen'){if(e.data.screen==='login'){data={...boot.data,authenticated:false};}else{data={...boot.data,authenticated:true};page=e.data.screen;}closeModal();render();}});window.parent.postMessage({type:'design:ready'},location.origin);}
  window.addEventListener('shop:ui-ready',()=>{if(window.ShopContext)window.ShopUI?.enhance(window.ShopContext);});
  if(boot.preview)render();else{if(data.authenticated)render();else loading();startSession();}
  setInterval(()=>{if(!document.hidden)updateCountdowns();},1000);
})();
