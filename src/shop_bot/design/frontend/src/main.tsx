import {createRoot, type Root} from 'react-dom/client';
import {Component, type ReactNode} from 'react';
import AccountCard from './components/kokonutui/account-card';
import AICheckout from './components/kokonutui/ai-checkout';
import TeamSelector from './components/kokonutui/team-selector';
import CurrencyTransfer from './components/kokonutui/currency-transfer';
import ReceiptPrinter from './components/kokonutui/receipt-printer';
import StackPanel, {type SettingSection} from './components/kokonutui/stack-panel';
import ScrollIndex from './components/kokonutui/scroll-index';
import type {ShopContext} from './contract';
import './ui.css';

const roots=new Map<HTMLElement,Root>();
class Boundary extends Component<{children:ReactNode},{error:boolean}> {
 state={error:false};
 static getDerivedStateFromError(){return {error:true}}
 componentDidCatch(error:Error){console.error('Shop UI:',error.message)}
 render(){return this.state.error?<p role="alert" className="rw-error">Не удалось показать этот блок. Обновите страницу.</p>:this.props.children}
}
function mount(node:HTMLElement,content:ReactNode){node.classList.add('rw-ui');let root=roots.get(node);if(!root){root=createRoot(node);roots.set(node,root)}root.render(<Boundary>{content}</Boundary>)}
function cleanup(scope:HTMLElement){for(const [node,root] of roots){if(scope===node||scope.contains(node)){root.unmount();roots.delete(node)}}}
function collect(){for(const [node,root] of roots){if(!node.isConnected){root.unmount();roots.delete(node)}}}
let lastGreeting='';
let enhancement=0;
async function enhance(context:ShopContext){
 const revision=++enhancement;
 collect();
 const profile=document.querySelector<HTMLElement>('[data-ui-account]');
 if(profile)mount(profile,<AccountCard user={context.data.user} active={context.data.keys.filter(k=>k.is_active).length} labels={context.config.texts}/>);
 const greeting=document.querySelector<HTMLElement>('.sb-brand .sb-label');
 if(greeting&&context.config.motion.enabled&&context.data.authenticated){
  const text=greeting.textContent||'';
  if(text&&text!==lastGreeting){lastGreeting=text;try{const {default:Typewriter}=await import('./components/kokonutui/type-writer');if(greeting.isConnected&&revision===enhancement)mount(greeting,<Typewriter sequences={[{text}]} as="span" autoLoop={false} typingSpeed={24} naturalVariance={false} typos={false} className="rw-typewriter" textClassName="rw-typewriter-text"/>)}catch{lastGreeting='';}}
 }
 const topo=document.getElementById('rw-topo');
 if(topo){const enabled=context.config.background.type==='topo'&&!context.wallpaperOff;topo.hidden=!enabled;if(enabled){try{const {default:Topo}=await import('./components/kokonutui/topo-background');if(topo.isConnected&&revision===enhancement)mount(topo,<Topo className="rw-topo-canvas" children={null} speed={context.config.motion.enabled&&context.config.motion.ambient?context.config.motion.speed*.18:0} labels={false} interactive={false}/>)}catch{topo.hidden=true}}else cleanup(topo)}
}
window.ShopUI={enhance,cleanup,
 checkout:(node,props)=>mount(node,<AICheckout {...props}/>),
 devices:(node,props)=>mount(node,<TeamSelector {...props as unknown as Parameters<typeof TeamSelector>[0]}/>),
 transfer:(node,props)=>mount(node,<CurrencyTransfer {...props as unknown as Parameters<typeof CurrencyTransfer>[0]}/>),
 receipt:(node,props)=>mount(node,<ReceiptPrinter {...props as unknown as Parameters<typeof ReceiptPrinter>[0]}/>),
};
window.dispatchEvent(new Event('shop:ui-ready'));

async function admin(){
 if(!document.body.classList.contains('sb-admin'))return;
 const main=document.querySelector<HTMLElement>('main');if(!main)return;
 const settings=location.pathname==='/settings';
 const headings=Array.from(main.querySelectorAll<HTMLElement>('h2,h3')).filter(h=>h.textContent?.trim()&&!h.closest('dialog,.modal')&&(settings||!h.closest('.hidden')));
 const sections:SettingSection[]=headings.slice(0,60).map((h,i)=>{const element=h.closest<HTMLElement>('section,form')||h;const id=element.id||(element.id='rw-section-'+i);const tab=element.closest<HTMLElement>('.tab-content');return {id,title:h.textContent!.trim(),element,activate:tab?()=>document.querySelector<HTMLButtonElement>('#settings-nav [data-tab="'+tab.id.replace(/^tab-/,'')+'"]')?.click():undefined}}).filter((s,i,a)=>a.findIndex(v=>v.id===s.id)===i);
 if(sections.length>2){const rail=document.createElement('div');main.append(rail);mount(rail,<ScrollIndex sections={sections}/>)}
 if(location.pathname==='/settings'&&sections.length){const node=document.createElement('div');main.prepend(node);mount(node,<StackPanel sections={sections}/>)}
 // Bklit reads the existing Chart.js datasets, including period changes.
 // No illustrative curves or made-up trends are used.
 const income=document.getElementById('incomeChart');
 if(income){
  try{
   const node=document.createElement('div');node.className='rw-chart-summary';income.parentElement?.after(node);
   const {LineSparkline}=await import('./components/charts/sparkline');
   const signatures=new WeakMap<HTMLElement,string>();
   const update=()=>{
    if(document.hidden||!node.isConnected)return;
    collect();
    const targets=[...document.querySelectorAll<HTMLElement>('[data-rw-chart]'),node];
    for(const target of targets){
     const canvas=target===node?income:document.getElementById(target.dataset.rwChart||'');
     const chart=Object.values(window.Chart?.instances||{}).find(c=>(c as unknown as {canvas:HTMLElement}).canvas===canvas);
     if(!chart)continue;
     const count=Math.max(0,...chart.data.datasets.map(d=>d.data.length));
     const rows=Array.from({length:count},(_,i)=>chart.data.datasets.reduce((sum,d)=>sum+(typeof d.data[i]==='number'?d.data[i] as number:0),0));
     const next=JSON.stringify(rows);if(next===signatures.get(target))continue;signatures.set(target,next);
     const chartNode=rows.length>1?<LineSparkline data={rows.map(value=>({value}))} dataKey="value" height={target===node?32:28} width={target===node?160:64} color="currentColor" animate={false}/>:null;
     mount(target,target===node?<div className="rw-chart-summary-inner"><span>Динамика за выбранный период</span>{chartNode||<span>Недостаточно данных</span>}</div>:chartNode);
    }
   };
   update();const timer=setInterval(update,2000);window.addEventListener('pagehide',()=>clearInterval(timer),{once:true});
  }catch{ /* Existing Chart.js graphs remain fully functional if an optional chunk fails. */ }
 }
}
admin();
