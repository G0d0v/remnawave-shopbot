/** Adapted for Remnawave SHOP from Kokonut UI (MIT).
 * Authors: Dorian Baffier / Kokonut UI. https://github.com/kokonut-labs/kokonutui
 * The shop supplies all account, order and device data; no demo transactions.
 */
import {useState} from 'react';
import {ShieldCheck, ArrowRight, Tag, KeyRound, LoaderCircle} from 'lucide-react';
import CartButton from './cart-button';
import {money, labelsFor, type CheckoutProps} from '../../contract';
export default function AICheckout({plan,host,tiers,methods,labels:customLabels,onPay,onPromo,preview}:CheckoutProps) {
 const labels=labelsFor(customLabels);
 const [device,setDevice]=useState(''), [traffic,setTraffic]=useState(''), [busy,setBusy]=useState(false), [error,setError]=useState(''), [promo,setPromo]=useState(''), [promoMessage,setPromoMessage]=useState(''), [base,setBase]=useState(plan.price);
 const d=tiers.tiers?.[Number(device)], tr=tiers.traffic_tiers?.[Number(traffic)];
 const factor=plan.days/30;
 const addons=(device && d?Math.max(0,d.device_count-(tiers.base_device_count||1))*d.price:0)+(traffic&&tr?tr.price:0);
 async function submit(method:string){if(busy)return;setBusy(true);setError('');try{await onPay(method);}catch(e){setError(e instanceof Error?e.message:labels.error);}finally{setBusy(false)}}
 async function apply(){if(!promo.trim()||busy)return;setBusy(true);setError('');try{const r=await onPromo(promo);setPromoMessage(r.message||labels.promo_applied||'Промокод применён');if(r.new_price!==undefined)setBase(Number(r.new_price));}catch(e){setError(e instanceof Error?e.message:labels.error);}finally{setBusy(false)}}
 return <section className="rw-checkout"><div className="rw-checkout-product rw-surface"><span className="rw-product-icon"><KeyRound size={26}/></span><div className="rw-grow"><small>{host}</small><h3>{plan.name}</h3><p>{plan.days} {labels.days}</p></div><strong id="sb-plan-price">{money(base+addons*factor)}</strong></div>
 {!!tiers.tiers?.length && <div className="rw-field"><span>{labels.devices}</span><select hidden aria-label={labels.devices} id="sb-device-tier" value={device} disabled={busy} onChange={e=>setDevice(e.target.value)}><option value=""/>{tiers.tiers.map((t,i)=><option key={i} value={String(i)}/>)}</select><CartButton label={labels.base_tier||'Базовый лимит'} selected={device===''} disabled={busy} onClick={()=>setDevice('')}/>{tiers.tiers.map((t,i)=><CartButton key={i} label={t.device_count+' · +'+money(Math.max(0,t.device_count-(tiers.base_device_count||1))*t.price*factor)+' / '+plan.days+' '+labels.days} selected={device===String(i)} disabled={busy} onClick={()=>setDevice(device===String(i)?'':String(i))}/>)}</div>}

 {!!tiers.traffic_tiers?.length && !tiers.hideTraffic && <div className="rw-field"><span>{labels.traffic}</span><select hidden id="sb-traffic-tier" value={traffic} onChange={e=>setTraffic(e.target.value)}><option value=""/>{tiers.traffic_tiers.map((t,i)=><option key={i} value={String(i)}/>)}</select><CartButton label={labels.base_tier||'Базовый лимит'} selected={traffic===''} disabled={busy} onClick={()=>setTraffic('')}/>{tiers.traffic_tiers.map((t,i)=><CartButton key={i} label={t.traffic_gb+' GB · +'+money(t.price*factor)+' / '+plan.days+' '+labels.days} selected={traffic===String(i)} disabled={busy} onClick={()=>setTraffic(traffic===String(i)?'':String(i))}/>)}</div>}
 <div className="rw-promo"><Tag size={17}/><input className="rw-input" id="sb-promo" value={promo} maxLength={100} placeholder={labels.promo} aria-label={labels.promo} disabled={busy} onChange={e=>setPromo(e.target.value)}/><button className="rw-button" disabled={busy||!promo.trim()} onClick={apply}>{labels.apply}</button></div><p className="rw-caption" role="status">{promoMessage}</p>
 {addons>0 && <p className="rw-caption">{labels.checkout_addons}: +{money(addons*factor)} / {plan.days} {labels.days}. {labels.checkout_total_hint}</p>}
 <div className="rw-divider"/><h3>{labels.payment}</h3><p className="rw-caption">{labels.checkout_choose_method}</p>{preview && <p className="rw-caption">{labels.checkout_preview}</p>}
 {error && <p className="rw-error" role="alert">{error}</p>}
 <div className="rw-methods">{methods.map(m=><button key={m.id} type="button" className="rw-button rw-method" disabled={busy} onClick={()=>submit(m.id)}><span>{m.name||m.label||m.id}</span>{busy?<LoaderCircle className="rw-spin" size={18}/>:<ArrowRight size={18}/>}</button>)}</div>{!methods.length&&<p className="rw-caption">{labels.no_payments||'Способы оплаты пока не настроены. Обратитесь в поддержку.'}</p>}
 <p className="rw-secure"><ShieldCheck size={15}/>{labels.checkout_secure}</p></section>;
}
