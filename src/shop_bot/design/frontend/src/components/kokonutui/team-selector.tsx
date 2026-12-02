/** Adapted for Remnawave SHOP from Kokonut UI (MIT).
 * Authors: Dorian Baffier / Kokonut UI. https://github.com/kokonut-labs/kokonutui
 * The shop supplies all account, order and device data; no demo transactions.
 */
import {useState} from 'react';
import {Laptop, Smartphone, Monitor, RefreshCw, Trash2, Cable} from 'lucide-react';
import {labelsFor} from '../../contract';
import type {Device} from '../../contract';
export default function TeamSelector({devices, label, empty, onDelete, onRefresh, onConnect, labels={}}: {labels?:Record<string,string>; devices: Device[]; label: string; empty: string; onDelete: (id:string)=>Promise<void>; onRefresh:()=>Promise<void>; onConnect:()=>void}) {
 const text=labelsFor(labels);
 const [busy,setBusy]=useState(''), [error,setError]=useState(''), [confirm,setConfirm]=useState('');
 async function run(id:string, task:()=>Promise<void>) {if(busy)return;setBusy(id);setError('');try{await task();setConfirm('');}catch(e){setError(e instanceof Error?e.message:text.operation_failed);}finally{setBusy('');}}
 return <section className="rw-device-selector"><div className="rw-section-head"><span>{label} <b className="rw-count">{devices.length}</b></span><button className="rw-icon-button" aria-label={text.device_refresh} disabled={!!busy} onClick={()=>run('refresh',onRefresh)}><RefreshCw size={17} className={busy==='refresh'?'rw-spin':''}/></button></div>
 {error && <p className="rw-error" role="alert">{error}</p>}
 {devices.length ? <ul className="rw-devices">{devices.map((d,i)=>{const id=String(d.hwid || d.deviceId || d.device_id || ''), name=d.deviceModel || d.device_model || d.platform || text.device_unknown, os=d.os || d.platform || '', Icon=/android|ios|iphone|phone/i.test(name+' '+os)?Smartphone:/mac|windows|linux/i.test(os)?Laptop:Monitor;return <li key={id||i} className="rw-device rw-surface"><span className="rw-device-icon"><Icon size={22}/></span><div className="rw-grow"><strong>{name}</strong><small>{[os,d.osVersion||d.os_version].filter(Boolean).join(' · ') || text.device_os_unknown}</small>{d.createdAt && <small>{text.device_added}: {new Date(d.createdAt).toLocaleDateString('ru-RU')}</small>}</div>{id && (confirm===id ? <div className="rw-confirm"><span>{text.device_disconnect_confirm}</span><button className="rw-button rw-danger" disabled={!!busy} onClick={()=>run(id,()=>onDelete(id))}>{text.yes}</button><button className="rw-button" onClick={()=>setConfirm('')}>{text.no}</button></div> : <button className="rw-icon-button" aria-label={text.device_disconnect+' '+name} disabled={!!busy} onClick={()=>setConfirm(id)}><Trash2 size={17}/></button>)}</li>})}</ul> : <div className="rw-empty rw-surface"><Cable size={32}/><h3>{empty}</h3><p>{text.device_empty_hint}</p><button className="rw-button rw-primary" onClick={onConnect}>{text.connect||'Подключить устройство'}</button></div>}
 </section>;
}
