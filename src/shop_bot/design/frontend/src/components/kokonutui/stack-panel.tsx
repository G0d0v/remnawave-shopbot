/** Adapted for Remnawave SHOP from Kokonut UI (MIT).
 * Authors: Dorian Baffier / Kokonut UI. https://github.com/kokonut-labs/kokonutui
 * The shop supplies all account, order and device data; no demo transactions.
 */
import {useState} from 'react';
import {ChevronRight, ArrowLeft, Search, Settings2} from 'lucide-react';
export interface SettingSection {id:string;title:string;element:HTMLElement;activate?:()=>void}
export default function StackPanel({sections}:{sections:SettingSection[]}) {
 const [query,setQuery]=useState(''),[open,setOpen]=useState(false);
 function jump(s:SettingSection){setOpen(false);s.activate?.();s.element.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth',block:'start'});const field=s.element.querySelector<HTMLElement>('input:not([type=hidden]),select:not([hidden]),textarea,button');field?.focus({preventScroll:true});}
 return <section className="rw-stack rw-surface"><button className="rw-stack-trigger" aria-expanded={open} onClick={()=>setOpen(!open)}>{open?<ArrowLeft size={18}/>:<Settings2 size={18}/>}<span>{open?'Найти раздел':'Быстрый переход к настройкам'}</span><ChevronRight size={18}/></button>{open&&<div className="rw-stack-page"><label className="rw-search"><Search size={16}/><input placeholder="Название раздела" aria-label="Поиск раздела настроек" value={query} onChange={e=>setQuery(e.target.value)}/></label><div className="rw-stack-list">{sections.filter(s=>s.title.toLocaleLowerCase().includes(query.toLocaleLowerCase())).map(s=><button key={s.id} onClick={()=>jump(s)}>{s.title}<ChevronRight size={16}/></button>)}</div></div>}</section>;
}
