/** Adapted for Remnawave SHOP from Kokonut UI (MIT).
 * Authors: Dorian Baffier / Kokonut UI. https://github.com/kokonut-labs/kokonutui
 * The shop supplies all account, order and device data; no demo transactions.
 */
import {ShoppingBag, Check, Plus} from 'lucide-react';
export default function CartButton({label, selected, disabled, onClick}: {label:string; selected:boolean; disabled?:boolean; onClick:()=>void}) {
 return <button type="button" className={'rw-cart-button '+(selected?'is-selected':'')} aria-pressed={selected} disabled={disabled} onClick={onClick}><ShoppingBag size={18}/><span>{label}</span>{selected?<Check size={17}/>:<Plus size={17}/>}</button>;
}
