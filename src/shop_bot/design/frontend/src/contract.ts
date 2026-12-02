import uiTexts from '../../ui_texts.json';
export const labelsFor=(labels:Record<string,string>={}):Record<string,string>=>({...uiTexts,...labels});
export interface ShopUser {id:number;name?:string;username?:string;balance?:number;spent?:number;referral_earned?:number}
export interface Device {hwid?:string;deviceId?:string;device_id?:string;deviceModel?:string;device_model?:string;platform?:string;os?:string;osVersion?:string;os_version?:string;createdAt?:string}
export interface Plan {id:number;name:string;days:number;price:number}
export interface Tiers {tiers?:{device_count:number;price:number}[];base_device_count?:number;traffic_tiers?:{tier_id:number;traffic_gb:number;price:number}[];hideTraffic?:boolean}
export interface CheckoutProps {plan:Plan;host:string;tiers:Tiers;methods:{id:string;name?:string;label?:string}[];labels:Record<string,string>;preview:boolean;onPay:(method:string)=>Promise<void>;onPromo:(code:string)=>Promise<{new_price?:number;message?:string}>}
export const money=(value:unknown)=>new Intl.NumberFormat('ru-RU',{maximumFractionDigits:2}).format(Number(value)||0)+' ₽';
export interface ShopContext {
 config:{brand:{title:string};background:{type:string;sphere_opacity:number};motion:{enabled:boolean;ambient:boolean;speed:number};texts:Record<string,string>};
 data:{user:ShopUser;keys:{is_active:boolean}[];authenticated:boolean};
 page:string;preview:boolean;wallpaperOff:boolean;
}
export interface ShopUI {
 enhance:(context:ShopContext)=>void;
 checkout:(node:HTMLElement,props:CheckoutProps)=>void;
 devices:(node:HTMLElement,props:Record<string,unknown>)=>void;
 transfer:(node:HTMLElement,props:Record<string,unknown>)=>void;
 receipt:(node:HTMLElement,props:Record<string,unknown>)=>void;
 cleanup:(scope:HTMLElement)=>void;
}
declare global {interface Window {ShopUI?:ShopUI;ShopContext?:ShopContext;Chart?: {instances:Record<string,{data:{datasets:{data:unknown[];label?:string}[]}}>}}}
