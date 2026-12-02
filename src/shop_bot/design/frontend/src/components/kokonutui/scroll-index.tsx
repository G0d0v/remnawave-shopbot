/** Adapted for Remnawave SHOP from Kokonut UI (MIT).
 * Authors: Dorian Baffier / Kokonut UI. https://github.com/kokonut-labs/kokonutui
 * The shop supplies all account, order and device data; no demo transactions.
 */
import {useEffect,useState} from 'react';
import type {SettingSection} from './stack-panel';
export default function ScrollIndex({sections}:{sections:SettingSection[]}) {
 const [active,setActive]=useState(0);
 useEffect(()=>{const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(entry.isIntersecting)setActive(sections.findIndex(s=>s.element===entry.target))}},{rootMargin:'-10% 0px -65% 0px'});sections.forEach(s=>observer.observe(s.element));return()=>observer.disconnect()},[sections]);
 return <nav className="rw-scroll-index" aria-label="Разделы страницы">{sections.map((s,i)=><button key={s.id} aria-label={s.title} title={s.title} aria-current={i===active?'location':undefined} onClick={()=>{s.activate?.();s.element.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth',block:'start'});}}><i/><span>{s.title}</span></button>)}</nav>;
}
