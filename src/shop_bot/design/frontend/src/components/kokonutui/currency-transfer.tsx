/** Adapted for Remnawave SHOP from Kokonut UI (MIT).
 * Authors: Dorian Baffier / Kokonut UI. https://github.com/kokonut-labs/kokonutui
 * The shop supplies all account, order and device data; no demo transactions.
 */
import {labelsFor} from '../../contract';
import {useState} from 'react';
import {ArrowUpRight, CircleCheck, CircleDashed, RefreshCw, ReceiptText} from 'lucide-react';
export default function CurrencyTransfer({id,url,message,onCheck,onOpen,paid=false,labels={}}: {labels?:Record<string,string>;id?:string;url?:string;message:string;onCheck:()=>Promise<boolean>;onOpen:()=>void;paid?:boolean}) {
 const text=labelsFor(labels);
 const [busy,setBusy]=useState(false), [confirmed,setConfirmed]=useState(paid), [error,setError]=useState(''), [checked,setChecked]=useState(false);
 async function check(){if(busy)return;setBusy(true);setError('');try{setConfirmed(await onCheck());setChecked(true);}catch(e){setError(e instanceof Error?e.message:text.transfer_check_error);}finally{setBusy(false)}}
 return <section className="rw-transfer"><div className="rw-transfer-mark">{confirmed?<CircleCheck size={40}/>:<ReceiptText size={40}/>}</div><h3>{confirmed?(text.payment_success||'Оплата подтверждена'):text.transfer_waiting}</h3><p className="rw-caption">{message}</p><ol className="rw-steps">{[text.transfer_created,text.transfer_payment,text.transfer_confirmation].map((s,i)=><li key={s} className={confirmed||i===0?'is-complete':''}>{confirmed||i===0?<CircleCheck size={18}/>:<CircleDashed size={18}/>}<span>{s}</span></li>)}</ol>{id&&<p className="rw-reference">ID: {id}</p>}
 {error&&<p className="rw-error" role="alert">{error}</p>}{checked&&!confirmed&&!error&&<p role="status" className="rw-caption">{text.transfer_pending}</p>}
 {!confirmed&&url&&<button className="rw-button rw-primary" onClick={onOpen}>{text.transfer_open}<ArrowUpRight size={18}/></button>}{!confirmed&&id&&<button className="rw-button" disabled={busy} onClick={check}><RefreshCw size={17} className={busy?'rw-spin':''}/>{busy?text.transfer_checking:(text.payment_check||'Проверить оплату')}</button>}</section>;
}
