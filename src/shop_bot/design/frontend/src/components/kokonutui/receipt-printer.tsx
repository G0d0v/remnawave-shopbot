/** Adapted for Remnawave SHOP from Kokonut UI (MIT).
 * Authors: Dorian Baffier / Kokonut UI. https://github.com/kokonut-labs/kokonutui
 * The shop supplies all account, order and device data; no demo transactions.
 */
import {labelsFor} from '../../contract';
import {useState} from 'react';
import {Printer, CircleCheck, Download} from 'lucide-react';
export interface Receipt {merchant:string;order?:string;item:string;amount?:number;date:string;paid:boolean}
export default function ReceiptPrinter({receipt,labels={}}:{receipt:Receipt;labels?:Record<string,string>}) {
 const text=labelsFor(labels);
 const [printed,setPrinted]=useState(false);
 // Only confirmed backend responses may create this component.
 if(!receipt.paid)return null;
 const lines=[receipt.merchant,text.receipt_operation,receipt.item,...(receipt.order?['ID: '+receipt.order]:[]),...(receipt.amount===undefined?[]:[text.receipt_amount+': '+new Intl.NumberFormat('ru-RU').format(receipt.amount)+' ₽']),receipt.date,text.payment_success||'Оплата подтверждена',text.receipt_notice];
 function download(){const url=URL.createObjectURL(new Blob([lines.join('\n')],{type:'text/plain;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='payment-receipt.txt';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
 return <section className="rw-printer"><div className="rw-printer-top"><Printer size={20}/><span>{text.receipt_title}</span><CircleCheck size={18}/></div><div className="rw-printer-slot"/><article className={'rw-receipt '+(printed?'is-printed':'')}><small>{receipt.merchant}</small><h3>{text.payment_success||'Оплата подтверждена'}</h3><div className="rw-receipt-rule"/><p>{receipt.item}</p>{receipt.order&&<p>ID: {receipt.order}</p>}{receipt.amount!==undefined&&<strong>{new Intl.NumberFormat('ru-RU').format(receipt.amount)} ₽</strong>}<small>{receipt.date}</small><div className="rw-receipt-rule"/><small>{text.receipt_notice}</small></article><button className="rw-button" onClick={()=>{setPrinted(true);download()}}><Download size={17}/>{text.receipt_save}</button></section>;
}
