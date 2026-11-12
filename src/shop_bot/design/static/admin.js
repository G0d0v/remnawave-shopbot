(() => {
  'use strict';
  const el=document.getElementById('design-icon-library');
  if(el)SBIcons.configure(JSON.parse(el.textContent));
  if(window.Chart){
    Chart.register({id:'shopbotAdminColors',beforeUpdate(chart){const style=getComputedStyle(document.documentElement),text=style.getPropertyValue('--admin-text').trim(),muted=style.getPropertyValue('--admin-muted').trim(),surface=style.getPropertyValue('--admin-surface').trim(),border=style.getPropertyValue('--admin-border').trim();chart.options.color=text;for(const axis of Object.values(chart.options.scales||{})){if(axis.ticks)axis.ticks.color=muted;if(axis.grid)axis.grid.color=border;if(axis.border)axis.border.color=border;}const plugins=chart.options.plugins||{};if(plugins.legend?.labels)plugins.legend.labels.color=muted;if(plugins.tooltip){Object.assign(plugins.tooltip,{backgroundColor:surface,titleColor:text,bodyColor:muted,borderColor:border});}for(const data of chart.data.datasets||[]){data.pointBorderColor=surface;data.pointHoverBorderColor=text;}}});
    window.addEventListener('shopbot:admin-theme',()=>{for(const chart of Object.values(Chart.instances||{}))chart.update('none');});
  }
  window.refreshDesignIcons=function(scope=document){scope.querySelectorAll('[data-sb-icon]').forEach(n=>{n.innerHTML=SBIcons.icon(n.dataset.sbIcon,{size:17,stroke:1.6});n.removeAttribute('data-sb-icon');});};
  refreshDesignIcons();
  function theme(mode){let resolved=mode==='system'?(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):mode;document.documentElement.dataset.adminMode=resolved;document.body.dataset.adminMode=resolved;document.documentElement.classList.toggle('dark',resolved==='dark');document.querySelectorAll('[data-admin-theme]').forEach(b=>b.classList.toggle('active',b.dataset.adminTheme===mode));try{localStorage.setItem('sb_admin_theme',mode);}catch{}}
  let selected='dark';try{selected=localStorage.getItem('sb_admin_theme')||'dark';}catch{}theme(selected);
  const chartThemeObserver=new MutationObserver(()=>window.dispatchEvent(new Event('shopbot:admin-theme')));
  chartThemeObserver.observe(document.documentElement,{attributes:true,attributeFilter:['data-admin-mode']});
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>{if(selected==='system')theme(selected);});
  document.querySelectorAll('[data-admin-theme]').forEach(b=>b.addEventListener('click',()=>{selected=b.dataset.adminTheme;theme(selected);}));
  document.querySelectorAll('[data-admin-action=nav]').forEach(b=>b.addEventListener('click',()=>{document.body.classList.toggle('sb-nav-open');}));
  document.addEventListener('keydown',e=>{if(e.key==='Escape')document.body.classList.remove('sb-nav-open');});
  const sidebar=document.getElementById('main-sidebar');
  sidebar?.addEventListener('scroll',()=>{try{sessionStorage.setItem('sb_sidebar_scroll',String(sidebar.scrollTop));}catch{}},{passive:true});
  function activeTool(tab){document.querySelectorAll('.sb-admin-more a').forEach(a=>{const u=new URL(a.href);if(u.pathname===location.pathname&&u.searchParams.has('tab')){if(u.searchParams.get('tab')===tab)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');}});}
  document.addEventListener('click',e=>{const tab=e.target.closest('#other-nav [data-tab]');if(tab)activeTool(tab.dataset.tab);});
  window.addEventListener('popstate',()=>activeTool(new URLSearchParams(location.search).get('tab')||'broadcast'));
  document.getElementById('rp-refresh-orders')?.addEventListener('click',async function(){
    const list=document.getElementById('rp-orders');this.disabled=true;
    const labels={created:'Создан',processing:'Ожидает подтверждения',paid:'Оплачен',expired:'Истёк',canceled:'Отменён',refunded:'Возврат',chargeback:'Чарджбек'};
    try{const response=await fetch('/api/settings/rollypay-orders');if(!response.ok)throw new Error();const result=await response.json();list.replaceChildren();
      if(!result.orders.length){const text=document.createElement('p');text.className='text-xs text-white/50';text.textContent='Платежей RollyPay пока нет';list.appendChild(text);}
      for(const order of result.orders){const row=document.createElement('div');row.className='rp-order';row.dataset.review=String(order.fulfillment==='review');const left=document.createElement('div'),title=document.createElement('strong'),detail=document.createElement('small'),right=document.createElement('div');title.textContent=order.amount+' ₽ · '+(labels[order.status]||order.status)+(order.sandbox?' · Тест':'');detail.textContent='ID '+order.user_id+' · '+order.order_id;left.append(title,detail);right.textContent=order.fulfillment==='review'?'Требует проверки':order.fulfillment==='completed'?'Выдано':order.fulfillment==='test'?'Тест проверен':order.fulfillment==='processing'?'Выдаётся':'Ожидание';if(order.note)row.title=order.note;row.append(left,right);list.appendChild(row);}
    }catch{list.textContent='Не удалось загрузить платежи. Обновите страницу и попробуйте снова.';}finally{this.disabled=false;}
  });
  // Existing pages retain their forms, IDs and endpoint-specific JavaScript.
  // The shared styles below deliberately target visual surfaces only.
})();
