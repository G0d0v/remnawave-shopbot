// @vitest-environment jsdom
import {afterEach,beforeEach,describe,it,expect,vi} from 'vitest';
import {act} from 'react';
import {createRoot,type Root} from 'react-dom/client';
import {readFileSync} from 'node:fs';
import TeamSelector from './components/kokonutui/team-selector';
import AICheckout from './components/kokonutui/ai-checkout';
import CurrencyTransfer from './components/kokonutui/currency-transfer';
import ReceiptPrinter from './components/kokonutui/receipt-printer';
import StackPanel from './components/kokonutui/stack-panel';
let root:Root|undefined;
beforeEach(()=>{document.body.innerHTML='<div id="test"></div>';vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT',true);vi.stubGlobal('matchMedia',()=>({matches:true,addEventListener(){},removeEventListener(){}}));});
afterEach(async()=>{if(root)await act(()=>root!.unmount());root=undefined;await act(()=>window.ShopUI?.cleanup(document.body));vi.restoreAllMocks();});
async function show(component:React.ReactNode){root=createRoot(document.getElementById('test')!);await act(()=>root!.render(component));}
async function click(text:string){const b=[...document.querySelectorAll('button')].find(x=>x.textContent?.includes(text));expect(b,'button '+text).toBeTruthy();await act(async()=>{b!.click();await Promise.resolve()})}
describe('shop UI operations',()=>{
 it('opens the owning settings tab before focusing its field',async()=>{const section=document.createElement('section');section.innerHTML='<input aria-label="Target setting">';document.body.append(section);const activate=vi.fn();section.scrollIntoView=vi.fn();await show(<StackPanel sections={[{id:'settings-target',title:'Платежи',element:section,activate}]}/>);await click('Быстрый переход');await click('Платежи');expect(activate).toHaveBeenCalledOnce();expect(document.activeElement).toBe(section.querySelector('input'));expect(section.scrollIntoView).toHaveBeenCalledOnce()});
 it('never displays a receipt for an unconfirmed payment',async()=>{await show(<ReceiptPrinter receipt={{merchant:'Shop',item:'Plan',paid:false,date:'now'}}/>);expect(document.querySelector('.rw-receipt')).toBeNull()});
 it('does not complete a payment because time elapsed or the check failed',async()=>{const check=vi.fn().mockResolvedValue(false);await show(<CurrencyTransfer id="local-test" message="Invoice" onOpen={()=>{}} onCheck={check}/>);expect(document.body.textContent).toContain('Ожидаем оплату');await click('Проверить оплату');expect(check).toHaveBeenCalledOnce();expect(document.body.textContent).toContain('Платёж пока не поступил');expect(document.body.textContent).not.toContain('Оплата подтверждена')});
 it('requires confirmation before disconnecting a real device',async()=>{const remove=vi.fn().mockResolvedValue(undefined);await show(<TeamSelector devices={[{hwid:'phone',deviceModel:'iPhone',osVersion:'18'}]} label="Устройства" empty="Нет" onDelete={remove} onRefresh={async()=>{}} onConnect={()=>{}}/>);await act(()=>document.querySelector<HTMLButtonElement>('[aria-label="Отключить iPhone"]')!.click());expect(remove).not.toHaveBeenCalled();await click('Да');expect(remove).toHaveBeenCalledExactlyOnceWith('phone')});
 it('does not offer deletion for a device without a HWID',async()=>{await show(<TeamSelector devices={[{deviceModel:'Unknown'}]} label="Устройства" empty="Нет" onDelete={async()=>{}} onRefresh={async()=>{}} onConnect={()=>{}}/>);expect(document.querySelector('[aria-label^="Отключить"]')).toBeNull();expect(document.body.textContent).toContain('Unknown')});
 it('shows API errors instead of a successful checkout',async()=>{const pay=vi.fn().mockRejectedValue(new Error('Payment provider unavailable'));await show(<AICheckout plan={{id:1,name:'Premium',days:30,price:200}} host="Local" tiers={{}} methods={[{id:'balance',name:'Баланс'}]} labels={{payment:'Оплата',promo:'Промокод',apply:'Применить',days:'дней'}} preview={false} onPay={pay} onPromo={async()=>({})}/>);await click('Баланс');expect(pay).toHaveBeenCalledExactlyOnceWith('balance');expect(document.querySelector('[role="alert"]')?.textContent).toContain('Payment provider unavailable');expect(document.querySelector<HTMLButtonElement>('.rw-method')?.disabled).toBe(false)});
 it('prorates the visible checkout extras for a seven day plan',async()=>{await show(<AICheckout plan={{id:1,name:'Неделя',days:7,price:70}} host="Local" tiers={{tiers:[{device_count:2,price:30}],base_device_count:1}} methods={[]} labels={{days:'дней'}} preview={false} onPay={async()=>{}} onPromo={async()=>({})}/>);await click('2 · +7 ₽');expect(document.querySelector('#sb-plan-price')?.textContent).toBe('77 ₽');expect(document.body.textContent).toContain('/ 7 дней')});
 it('keeps the existing WebApp API, device actions and checkout working together',async()=>{
  const fixtures=JSON.parse(readFileSync('./test-fixtures.json','utf8'));
  document.open();document.write(fixtures.webapp);document.close();
  const boot=document.getElementById('sb-bootstrap')!;const bootstrap=JSON.parse(boot.textContent!);bootstrap.data=fixtures.state;bootstrap.preview=false;bootstrap.config.motion.enabled=false;boot.textContent=JSON.stringify(bootstrap);
  vi.stubGlobal('scrollTo',()=>{});
  let paid=false;const requests:{path:string;body:Record<string,unknown>}[]=[];
  vi.stubGlobal('fetch',async(path:string,options:RequestInit={})=>{const body=options.body?JSON.parse(String(options.body)):{};requests.push({path,body});let result:unknown={ok:true};if(path==='/design-api/session')result={ok:true,data:fixtures.state,config:bootstrap.config,token:'local-only'};
   else if(path==='/api/key/devices')result={ok:true,devices:[{hwid:'device-one',deviceModel:'Test phone',osVersion:'Android 15'}]};
   else if(path==='/api/payment-methods')result={methods:[{id:'balance',name:'Баланс'}]};
   else if(path==='/api/device-tiers')result={tiers:[{device_count:5,price:20}],base_device_count:1,traffic_tiers:[{tier_id:7,traffic_gb:50,price:10}]};
   else if(path==='/api/create-payment')result={ok:true,paid:false,payment_id:'local-invoice'};
   else if(path==='/api/check-payment')result={ok:true,paid};
   else if(path==='/design-api/state')result={data:fixtures.state,config:bootstrap.config};
   return {ok:true,status:200,json:async()=>result};});
  await import('./main');
  const source=(name:string)=>readFileSync('../static/'+name,'utf8');
  await act(async()=>{window.eval(source('icons.js'));window.eval(source('webapp.js'));await new Promise(r=>setTimeout(r,20))});
  const action=async(selector:string)=>{const node=document.querySelector<HTMLButtonElement>(selector);expect(node,selector).toBeTruthy();await act(async()=>{node!.click();await new Promise(r=>setTimeout(r,20))})};
  await action('[data-action="devices"]');await action('[data-action="devices-key"]');expect(document.body.textContent).toContain('Test phone');
  await action('[data-action="close"]');await action('[data-action="buy"]');await action('[data-action="host"]');await action('[data-action="plan"]');
  expect(document.querySelector('.rw-checkout')).toBeTruthy();
  const tier=document.querySelector<HTMLSelectElement>('#sb-device-tier')!;
  await act(()=>{tier.value='0';tier.dispatchEvent(new Event('change',{bubbles:true}))});
  await click('Баланс');
  expect(requests.find(r=>r.path==='/api/create-payment')?.body.tier_device_count).toBe(5);
  expect(document.querySelector('.rw-transfer')).toBeTruthy();expect(document.querySelector('.rw-receipt')).toBeNull();
  await click('Проверить оплату');expect(document.querySelector('.rw-receipt')).toBeNull();
  paid=true;await click('Проверить оплату');expect(document.querySelector('.rw-receipt')).toBeTruthy();
  expect(document.body.textContent).toContain('Оплата подтверждена');
 });
});
