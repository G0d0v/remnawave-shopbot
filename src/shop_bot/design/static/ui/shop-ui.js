const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["assets/type-writer-CoiDKFIa.js","assets/react-runtime-BwpUwQJC.js","assets/react-CWmrq9UJ.js","assets/utils-Ct2SWoHG.js","assets/topo-background-C_CeHY9j.js","assets/sparkline-Qqv9x8YG.js"])))=>i.map(i=>d[i]);
var te=Object.defineProperty;var se=(t,r,s)=>r in t?te(t,r,{enumerable:!0,configurable:!0,writable:!0,value:s}):t[r]=s;var F=(t,r,s)=>se(t,typeof r!="symbol"?r+"":r,s);import{r as f,j as e,c as ne}from"./assets/react-runtime-BwpUwQJC.js";const re="modulepreload",ae=function(t){return"/"+t},W={},P=function(r,s,i){let l=Promise.resolve();if(s&&s.length>0){let n=function(d){return Promise.all(d.map(m=>Promise.resolve(m).then(x=>({status:"fulfilled",value:x}),x=>({status:"rejected",reason:x}))))};document.getElementsByTagName("link");const a=document.querySelector("meta[property=csp-nonce]"),c=(a==null?void 0:a.nonce)||(a==null?void 0:a.getAttribute("nonce"));l=n(s.map(d=>{if(d=ae(d),d in W)return;W[d]=!0;const m=d.endsWith(".css"),x=m?'[rel="stylesheet"]':"";if(document.querySelector(`link[href="${d}"]${x}`))return;const w=document.createElement("link");if(w.rel=m?"stylesheet":re,m||(w.as="script"),w.crossOrigin="",w.href=d,c&&w.setAttribute("nonce",c),document.head.appendChild(w),m)return new Promise((h,k)=>{w.addEventListener("load",h),w.addEventListener("error",()=>k(new Error(`Unable to preload CSS for ${d}`)))})}))}function o(n){const a=new Event("vite:preloadError",{cancelable:!0});if(a.payload=n,window.dispatchEvent(a),!a.defaultPrevented)throw n}return l.then(n=>{for(const a of n||[])a.status==="rejected"&&o(a.reason);return r().catch(o)})};/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ce=t=>t.replace(/([a-z0-9])([A-Z])/g,"$1-$2").toLowerCase(),Z=(...t)=>t.filter((r,s,i)=>!!r&&r.trim()!==""&&i.indexOf(r)===s).join(" ").trim();/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */var ie={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:2,strokeLinecap:"round",strokeLinejoin:"round"};/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const oe=f.forwardRef(({color:t="currentColor",size:r=24,strokeWidth:s=2,absoluteStrokeWidth:i,className:l="",children:o,iconNode:n,...a},c)=>f.createElement("svg",{ref:c,...ie,width:r,height:r,stroke:t,strokeWidth:i?Number(s)*24/Number(r):s,className:Z("lucide",l),...a},[...n.map(([d,m])=>f.createElement(d,m)),...Array.isArray(o)?o:[o]]));/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const p=(t,r)=>{const s=f.forwardRef(({className:i,...l},o)=>f.createElement(oe,{ref:o,iconNode:r,className:Z(`lucide-${ce(t)}`,i),...l}));return s.displayName=`${t}`,s};/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const le=p("ArrowLeft",[["path",{d:"m12 19-7-7 7-7",key:"1l729n"}],["path",{d:"M19 12H5",key:"x3x0zl"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const de=p("ArrowRight",[["path",{d:"M5 12h14",key:"1ays0h"}],["path",{d:"m12 5 7 7-7 7",key:"xquz4c"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const he=p("ArrowUpRight",[["path",{d:"M7 7h10v10",key:"1tivn9"}],["path",{d:"M7 17 17 7",key:"1vkiza"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ue=p("Cable",[["path",{d:"M17 21v-2a1 1 0 0 1-1-1v-1a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v1a1 1 0 0 1-1 1",key:"10bnsj"}],["path",{d:"M19 15V6.5a1 1 0 0 0-7 0v11a1 1 0 0 1-7 0V9",key:"1eqmu1"}],["path",{d:"M21 21v-2h-4",key:"14zm7j"}],["path",{d:"M3 5h4V3",key:"z442eg"}],["path",{d:"M7 5a1 1 0 0 1 1 1v1a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a1 1 0 0 1 1-1V3",key:"ebdjd7"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const me=p("Check",[["path",{d:"M20 6 9 17l-5-5",key:"1gmf2c"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const K=p("ChevronRight",[["path",{d:"m9 18 6-6-6-6",key:"mthhwq"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const D=p("CircleCheck",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"m9 12 2 2 4-4",key:"dzmm74"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const pe=p("CircleDashed",[["path",{d:"M10.1 2.182a10 10 0 0 1 3.8 0",key:"5ilxe3"}],["path",{d:"M13.9 21.818a10 10 0 0 1-3.8 0",key:"11zvb9"}],["path",{d:"M17.609 3.721a10 10 0 0 1 2.69 2.7",key:"1iw5b2"}],["path",{d:"M2.182 13.9a10 10 0 0 1 0-3.8",key:"c0bmvh"}],["path",{d:"M20.279 17.609a10 10 0 0 1-2.7 2.69",key:"1ruxm7"}],["path",{d:"M21.818 10.1a10 10 0 0 1 0 3.8",key:"qkgqxc"}],["path",{d:"M3.721 6.391a10 10 0 0 1 2.7-2.69",key:"1mcia2"}],["path",{d:"M6.391 20.279a10 10 0 0 1-2.69-2.7",key:"1fvljs"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const fe=p("Download",[["path",{d:"M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4",key:"ih7n3h"}],["polyline",{points:"7 10 12 15 17 10",key:"2ggqvy"}],["line",{x1:"12",x2:"12",y1:"15",y2:"3",key:"1vk2je"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const G=p("KeyRound",[["path",{d:"M2.586 17.414A2 2 0 0 0 2 18.828V21a1 1 0 0 0 1 1h3a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h1a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h.172a2 2 0 0 0 1.414-.586l.814-.814a6.5 6.5 0 1 0-4-4z",key:"1s6t7t"}],["circle",{cx:"16.5",cy:"7.5",r:".5",fill:"currentColor",key:"w0ekpg"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const xe=p("Laptop",[["path",{d:"M20 16V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9m16 0H4m16 0 1.28 2.55a1 1 0 0 1-.9 1.45H3.62a1 1 0 0 1-.9-1.45L4 16",key:"tarvll"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ye=p("LoaderCircle",[["path",{d:"M21 12a9 9 0 1 1-6.219-8.56",key:"13zald"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const je=p("Monitor",[["rect",{width:"20",height:"14",x:"2",y:"3",rx:"2",key:"48i651"}],["line",{x1:"8",x2:"16",y1:"21",y2:"21",key:"1svkeh"}],["line",{x1:"12",x2:"12",y1:"17",y2:"21",key:"vw1qmm"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const we=p("Plus",[["path",{d:"M5 12h14",key:"1ays0h"}],["path",{d:"M12 5v14",key:"s699le"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ve=p("Printer",[["path",{d:"M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2",key:"143wyd"}],["path",{d:"M6 9V3a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v6",key:"1itne7"}],["rect",{x:"6",y:"14",width:"12",height:"8",rx:"1",key:"1ue0tg"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ke=p("ReceiptText",[["path",{d:"M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z",key:"q3az6g"}],["path",{d:"M14 8H8",key:"1l3xfs"}],["path",{d:"M16 12H8",key:"1fr5h0"}],["path",{d:"M13 16H8",key:"wsln4y"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const J=p("RefreshCw",[["path",{d:"M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8",key:"v9h5vc"}],["path",{d:"M21 3v5h-5",key:"1q7to0"}],["path",{d:"M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16",key:"3uifl3"}],["path",{d:"M8 16H3v5",key:"1cv678"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ge=p("Search",[["circle",{cx:"11",cy:"11",r:"8",key:"4ej97u"}],["path",{d:"m21 21-4.3-4.3",key:"1qie3q"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const be=p("Settings2",[["path",{d:"M20 7h-9",key:"3s1dr2"}],["path",{d:"M14 17H5",key:"gfn3mx"}],["circle",{cx:"17",cy:"17",r:"3",key:"18b49y"}],["circle",{cx:"7",cy:"7",r:"3",key:"dfmy0x"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const _e=p("ShieldCheck",[["path",{d:"M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z",key:"oel41y"}],["path",{d:"m9 12 2 2 4-4",key:"dzmm74"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ne=p("ShoppingBag",[["path",{d:"M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z",key:"hou9p0"}],["path",{d:"M3 6h18",key:"d0wm0j"}],["path",{d:"M16 10a4 4 0 0 1-8 0",key:"1ltviw"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ce=p("Smartphone",[["rect",{width:"14",height:"20",x:"5",y:"2",rx:"2",ry:"2",key:"1yt0o3"}],["path",{d:"M12 18h.01",key:"mhygvu"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Se=p("Tag",[["path",{d:"M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z",key:"vktsd0"}],["circle",{cx:"7.5",cy:"7.5",r:".5",fill:"currentColor",key:"kqv944"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Me=p("Trash2",[["path",{d:"M3 6h18",key:"d0wm0j"}],["path",{d:"M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6",key:"4alrt4"}],["path",{d:"M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2",key:"v07s0e"}],["line",{x1:"10",x2:"10",y1:"11",y2:"17",key:"1uufr5"}],["line",{x1:"14",x2:"14",y1:"11",y2:"17",key:"xtxkd"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ze=p("UserRound",[["circle",{cx:"12",cy:"8",r:"5",key:"1hypcn"}],["path",{d:"M20 21a8 8 0 0 0-16 0",key:"rfgkzh"}]]);/**
 * @license lucide-react v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ee=p("Wallet",[["path",{d:"M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1",key:"18etb6"}],["path",{d:"M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4",key:"xoc0q4"}]]),Le="Обновить устройства",Re="Устройство",Ie="Версия ОС не указана",Ae="Добавлено",qe="Отключить",Ve="Отключить устройство?",Te="Устройства появятся после добавления подписки в VPN-клиент, который передаёт HWID.",Pe="Да",De="Нет",Be="Не удалось выполнить действие",Ue="Выберите способ оплаты",He="Предпросмотр · реальные платежи отключены",Oe="Дополнения",$e="Итог с учётом срока и промокода будет указан в счёте.",Fe="Подтверждение оплаты проверяет сервер",We="Ожидаем оплату",Ke="Счёт создан",Ze="Оплата",Ge="Подтверждение",Je="Перейти к оплате",Qe="Проверяем…",Xe="Не удалось проверить платёж",Ye="Платёж пока не поступил. Проверьте через несколько секунд.",et="Квитанция об операции",tt="Подтверждение операции",st="Сумма",nt="Информационная квитанция. Не является фискальным чеком.",rt="Сохранить квитанцию",at={device_refresh:Le,device_unknown:Re,device_os_unknown:Ie,device_added:Ae,device_disconnect:qe,device_disconnect_confirm:Ve,device_empty_hint:Te,yes:Pe,no:De,operation_failed:Be,checkout_choose_method:Ue,checkout_preview:He,checkout_addons:Oe,checkout_total_hint:$e,checkout_secure:Fe,transfer_waiting:We,transfer_created:Ke,transfer_payment:Ze,transfer_confirmation:Ge,transfer_open:Je,transfer_checking:Qe,transfer_check_error:Xe,transfer_pending:Ye,receipt_title:et,receipt_operation:tt,receipt_amount:st,receipt_notice:nt,receipt_save:rt},I=(t={})=>({...at,...t}),z=t=>new Intl.NumberFormat("ru-RU",{maximumFractionDigits:2}).format(Number(t)||0)+" ₽";function ct({user:t,active:r,labels:s}){return e.jsxs("section",{className:"rw-account rw-surface",children:[e.jsxs("div",{className:"rw-account-person",children:[e.jsx("span",{className:"rw-avatar","aria-hidden":"true",children:e.jsx(ze,{size:22})}),e.jsxs("div",{children:[e.jsx("h2",{children:t.name||t.username||s.profile}),e.jsxs("p",{children:[t.username?"@"+t.username:"Telegram"," · ID ",t.id]})]})]}),e.jsxs("div",{className:"rw-account-stats",children:[e.jsxs("div",{children:[e.jsx(Ee,{size:16}),e.jsxs("span",{children:[s.balance,e.jsx("strong",{children:z(t.balance)})]})]}),e.jsxs("div",{children:[e.jsx(G,{size:16}),e.jsxs("span",{children:[s.active,e.jsx("strong",{children:r})]})]})]})]})}function R({label:t,selected:r,disabled:s,onClick:i}){return e.jsxs("button",{type:"button",className:"rw-cart-button "+(r?"is-selected":""),"aria-pressed":r,disabled:s,onClick:i,children:[e.jsx(Ne,{size:18}),e.jsx("span",{children:t}),r?e.jsx(me,{size:17}):e.jsx(we,{size:17})]})}function it({plan:t,host:r,tiers:s,methods:i,labels:l,onPay:o,onPromo:n,preview:a}){var U,H,O,$;const c=I(l),[d,m]=f.useState(""),[x,w]=f.useState(""),[h,k]=f.useState(!1),[j,g]=f.useState(""),[y,b]=f.useState(""),[C,_]=f.useState(""),[E,A]=f.useState(t.price),S=(U=s.tiers)==null?void 0:U[Number(d)],B=(H=s.traffic_tiers)==null?void 0:H[Number(x)],L=t.days/30,q=(d&&S?Math.max(0,S.device_count-(s.base_device_count||1))*S.price:0)+(x&&B?B.price:0);async function Y(u){if(!h){k(!0),g("");try{await o(u)}catch(v){g(v instanceof Error?v.message:c.error)}finally{k(!1)}}}async function ee(){if(!(!y.trim()||h)){k(!0),g("");try{const u=await n(y);_(u.message||c.promo_applied||"Промокод применён"),u.new_price!==void 0&&A(Number(u.new_price))}catch(u){g(u instanceof Error?u.message:c.error)}finally{k(!1)}}}return e.jsxs("section",{className:"rw-checkout",children:[e.jsxs("div",{className:"rw-checkout-product rw-surface",children:[e.jsx("span",{className:"rw-product-icon",children:e.jsx(G,{size:26})}),e.jsxs("div",{className:"rw-grow",children:[e.jsx("small",{children:r}),e.jsx("h3",{children:t.name}),e.jsxs("p",{children:[t.days," ",c.days]})]}),e.jsx("strong",{id:"sb-plan-price",children:z(E+q*L)})]}),!!((O=s.tiers)!=null&&O.length)&&e.jsxs("div",{className:"rw-field",children:[e.jsx("span",{children:c.devices}),e.jsxs("select",{hidden:!0,"aria-label":c.devices,id:"sb-device-tier",value:d,disabled:h,onChange:u=>m(u.target.value),children:[e.jsx("option",{value:""}),s.tiers.map((u,v)=>e.jsx("option",{value:String(v)},v))]}),e.jsx(R,{label:c.base_tier||"Базовый лимит",selected:d==="",disabled:h,onClick:()=>m("")}),s.tiers.map((u,v)=>e.jsx(R,{label:u.device_count+" · +"+z(Math.max(0,u.device_count-(s.base_device_count||1))*u.price*L)+" / "+t.days+" "+c.days,selected:d===String(v),disabled:h,onClick:()=>m(d===String(v)?"":String(v))},v))]}),!!(($=s.traffic_tiers)!=null&&$.length)&&!s.hideTraffic&&e.jsxs("div",{className:"rw-field",children:[e.jsx("span",{children:c.traffic}),e.jsxs("select",{hidden:!0,id:"sb-traffic-tier",value:x,onChange:u=>w(u.target.value),children:[e.jsx("option",{value:""}),s.traffic_tiers.map((u,v)=>e.jsx("option",{value:String(v)},v))]}),e.jsx(R,{label:c.base_tier||"Базовый лимит",selected:x==="",disabled:h,onClick:()=>w("")}),s.traffic_tiers.map((u,v)=>e.jsx(R,{label:u.traffic_gb+" GB · +"+z(u.price*L)+" / "+t.days+" "+c.days,selected:x===String(v),disabled:h,onClick:()=>w(x===String(v)?"":String(v))},v))]}),e.jsxs("div",{className:"rw-promo",children:[e.jsx(Se,{size:17}),e.jsx("input",{className:"rw-input",id:"sb-promo",value:y,maxLength:100,placeholder:c.promo,"aria-label":c.promo,disabled:h,onChange:u=>b(u.target.value)}),e.jsx("button",{className:"rw-button",disabled:h||!y.trim(),onClick:ee,children:c.apply})]}),e.jsx("p",{className:"rw-caption",role:"status",children:C}),q>0&&e.jsxs("p",{className:"rw-caption",children:[c.checkout_addons,": +",z(q*L)," / ",t.days," ",c.days,". ",c.checkout_total_hint]}),e.jsx("div",{className:"rw-divider"}),e.jsx("h3",{children:c.payment}),e.jsx("p",{className:"rw-caption",children:c.checkout_choose_method}),a&&e.jsx("p",{className:"rw-caption",children:c.checkout_preview}),j&&e.jsx("p",{className:"rw-error",role:"alert",children:j}),e.jsx("div",{className:"rw-methods",children:i.map(u=>e.jsxs("button",{type:"button",className:"rw-button rw-method",disabled:h,onClick:()=>Y(u.id),children:[e.jsx("span",{children:u.name||u.label||u.id}),h?e.jsx(ye,{className:"rw-spin",size:18}):e.jsx(de,{size:18})]},u.id))}),!i.length&&e.jsx("p",{className:"rw-caption",children:c.no_payments||"Способы оплаты пока не настроены. Обратитесь в поддержку."}),e.jsxs("p",{className:"rw-secure",children:[e.jsx(_e,{size:15}),c.checkout_secure]})]})}function ot({devices:t,label:r,empty:s,onDelete:i,onRefresh:l,onConnect:o,labels:n={}}){const a=I(n),[c,d]=f.useState(""),[m,x]=f.useState(""),[w,h]=f.useState("");async function k(j,g){if(!c){d(j),x("");try{await g(),h("")}catch(y){x(y instanceof Error?y.message:a.operation_failed)}finally{d("")}}}return e.jsxs("section",{className:"rw-device-selector",children:[e.jsxs("div",{className:"rw-section-head",children:[e.jsxs("span",{children:[r," ",e.jsx("b",{className:"rw-count",children:t.length})]}),e.jsx("button",{className:"rw-icon-button","aria-label":a.device_refresh,disabled:!!c,onClick:()=>k("refresh",l),children:e.jsx(J,{size:17,className:c==="refresh"?"rw-spin":""})})]}),m&&e.jsx("p",{className:"rw-error",role:"alert",children:m}),t.length?e.jsx("ul",{className:"rw-devices",children:t.map((j,g)=>{const y=String(j.hwid||j.deviceId||j.device_id||""),b=j.deviceModel||j.device_model||j.platform||a.device_unknown,C=j.os||j.platform||"",_=/android|ios|iphone|phone/i.test(b+" "+C)?Ce:/mac|windows|linux/i.test(C)?xe:je;return e.jsxs("li",{className:"rw-device rw-surface",children:[e.jsx("span",{className:"rw-device-icon",children:e.jsx(_,{size:22})}),e.jsxs("div",{className:"rw-grow",children:[e.jsx("strong",{children:b}),e.jsx("small",{children:[C,j.osVersion||j.os_version].filter(Boolean).join(" · ")||a.device_os_unknown}),j.createdAt&&e.jsxs("small",{children:[a.device_added,": ",new Date(j.createdAt).toLocaleDateString("ru-RU")]})]}),y&&(w===y?e.jsxs("div",{className:"rw-confirm",children:[e.jsx("span",{children:a.device_disconnect_confirm}),e.jsx("button",{className:"rw-button rw-danger",disabled:!!c,onClick:()=>k(y,()=>i(y)),children:a.yes}),e.jsx("button",{className:"rw-button",onClick:()=>h(""),children:a.no})]}):e.jsx("button",{className:"rw-icon-button","aria-label":a.device_disconnect+" "+b,disabled:!!c,onClick:()=>h(y),children:e.jsx(Me,{size:17})}))]},y||g)})}):e.jsxs("div",{className:"rw-empty rw-surface",children:[e.jsx(ue,{size:32}),e.jsx("h3",{children:s}),e.jsx("p",{children:a.device_empty_hint}),e.jsx("button",{className:"rw-button rw-primary",onClick:o,children:a.connect||"Подключить устройство"})]})]})}function lt({id:t,url:r,message:s,onCheck:i,onOpen:l,paid:o=!1,labels:n={}}){const a=I(n),[c,d]=f.useState(!1),[m,x]=f.useState(o),[w,h]=f.useState(""),[k,j]=f.useState(!1);async function g(){if(!c){d(!0),h("");try{x(await i()),j(!0)}catch(y){h(y instanceof Error?y.message:a.transfer_check_error)}finally{d(!1)}}}return e.jsxs("section",{className:"rw-transfer",children:[e.jsx("div",{className:"rw-transfer-mark",children:m?e.jsx(D,{size:40}):e.jsx(ke,{size:40})}),e.jsx("h3",{children:m?a.payment_success||"Оплата подтверждена":a.transfer_waiting}),e.jsx("p",{className:"rw-caption",children:s}),e.jsx("ol",{className:"rw-steps",children:[a.transfer_created,a.transfer_payment,a.transfer_confirmation].map((y,b)=>e.jsxs("li",{className:m||b===0?"is-complete":"",children:[m||b===0?e.jsx(D,{size:18}):e.jsx(pe,{size:18}),e.jsx("span",{children:y})]},y))}),t&&e.jsxs("p",{className:"rw-reference",children:["ID: ",t]}),w&&e.jsx("p",{className:"rw-error",role:"alert",children:w}),k&&!m&&!w&&e.jsx("p",{role:"status",className:"rw-caption",children:a.transfer_pending}),!m&&r&&e.jsxs("button",{className:"rw-button rw-primary",onClick:l,children:[a.transfer_open,e.jsx(he,{size:18})]}),!m&&t&&e.jsxs("button",{className:"rw-button",disabled:c,onClick:g,children:[e.jsx(J,{size:17,className:c?"rw-spin":""}),c?a.transfer_checking:a.payment_check||"Проверить оплату"]})]})}function dt({receipt:t,labels:r={}}){const s=I(r),[i,l]=f.useState(!1);if(!t.paid)return null;const o=[t.merchant,s.receipt_operation,t.item,...t.order?["ID: "+t.order]:[],...t.amount===void 0?[]:[s.receipt_amount+": "+new Intl.NumberFormat("ru-RU").format(t.amount)+" ₽"],t.date,s.payment_success||"Оплата подтверждена",s.receipt_notice];function n(){const a=URL.createObjectURL(new Blob([o.join(`
`)],{type:"text/plain;charset=utf-8"})),c=document.createElement("a");c.href=a,c.download="payment-receipt.txt",c.click(),setTimeout(()=>URL.revokeObjectURL(a),1e3)}return e.jsxs("section",{className:"rw-printer",children:[e.jsxs("div",{className:"rw-printer-top",children:[e.jsx(ve,{size:20}),e.jsx("span",{children:s.receipt_title}),e.jsx(D,{size:18})]}),e.jsx("div",{className:"rw-printer-slot"}),e.jsxs("article",{className:"rw-receipt "+(i?"is-printed":""),children:[e.jsx("small",{children:t.merchant}),e.jsx("h3",{children:s.payment_success||"Оплата подтверждена"}),e.jsx("div",{className:"rw-receipt-rule"}),e.jsx("p",{children:t.item}),t.order&&e.jsxs("p",{children:["ID: ",t.order]}),t.amount!==void 0&&e.jsxs("strong",{children:[new Intl.NumberFormat("ru-RU").format(t.amount)," ₽"]}),e.jsx("small",{children:t.date}),e.jsx("div",{className:"rw-receipt-rule"}),e.jsx("small",{children:s.receipt_notice})]}),e.jsxs("button",{className:"rw-button",onClick:()=>{l(!0),n()},children:[e.jsx(fe,{size:17}),s.receipt_save]})]})}function ht({sections:t}){const[r,s]=f.useState(""),[i,l]=f.useState(!1);function o(n){var c;l(!1),(c=n.activate)==null||c.call(n),n.element.scrollIntoView({behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth",block:"start"});const a=n.element.querySelector("input:not([type=hidden]),select:not([hidden]),textarea,button");a==null||a.focus({preventScroll:!0})}return e.jsxs("section",{className:"rw-stack rw-surface",children:[e.jsxs("button",{className:"rw-stack-trigger","aria-expanded":i,onClick:()=>l(!i),children:[i?e.jsx(le,{size:18}):e.jsx(be,{size:18}),e.jsx("span",{children:i?"Найти раздел":"Быстрый переход к настройкам"}),e.jsx(K,{size:18})]}),i&&e.jsxs("div",{className:"rw-stack-page",children:[e.jsxs("label",{className:"rw-search",children:[e.jsx(ge,{size:16}),e.jsx("input",{placeholder:"Название раздела","aria-label":"Поиск раздела настроек",value:r,onChange:n=>s(n.target.value)})]}),e.jsx("div",{className:"rw-stack-list",children:t.filter(n=>n.title.toLocaleLowerCase().includes(r.toLocaleLowerCase())).map(n=>e.jsxs("button",{onClick:()=>o(n),children:[n.title,e.jsx(K,{size:16})]},n.id))})]})]})}function ut({sections:t}){const[r,s]=f.useState(0);return f.useEffect(()=>{const i=new IntersectionObserver(l=>{for(const o of l)o.isIntersecting&&s(t.findIndex(n=>n.element===o.target))},{rootMargin:"-10% 0px -65% 0px"});return t.forEach(l=>i.observe(l.element)),()=>i.disconnect()},[t]),e.jsx("nav",{className:"rw-scroll-index","aria-label":"Разделы страницы",children:t.map((i,l)=>e.jsxs("button",{"aria-label":i.title,title:i.title,"aria-current":l===r?"location":void 0,onClick:()=>{var o;(o=i.activate)==null||o.call(i),i.element.scrollIntoView({behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth",block:"start"})},children:[e.jsx("i",{}),e.jsx("span",{children:i.title})]},i.id))})}const M=new Map;class mt extends f.Component{constructor(){super(...arguments);F(this,"state",{error:!1})}static getDerivedStateFromError(){return{error:!0}}componentDidCatch(s){console.error("Shop UI:",s.message)}render(){return this.state.error?e.jsx("p",{role:"alert",className:"rw-error",children:"Не удалось показать этот блок. Обновите страницу."}):this.props.children}}function N(t,r){t.classList.add("rw-ui");let s=M.get(t);s||(s=ne.createRoot(t),M.set(t,s)),s.render(e.jsx(mt,{children:r}))}function Q(t){for(const[r,s]of M)(t===r||t.contains(r))&&(s.unmount(),M.delete(r))}function X(){for(const[t,r]of M)t.isConnected||(r.unmount(),M.delete(t))}let V="",T=0;async function pt(t){const r=++T;X();const s=document.querySelector("[data-ui-account]");s&&N(s,e.jsx(ct,{user:t.data.user,active:t.data.keys.filter(o=>o.is_active).length,labels:t.config.texts}));const i=document.querySelector(".sb-brand .sb-label");if(i&&t.config.motion.enabled&&t.data.authenticated){const o=i.textContent||"";if(o&&o!==V){V=o;try{const{default:n}=await P(async()=>{const{default:a}=await import("./assets/type-writer-CoiDKFIa.js");return{default:a}},__vite__mapDeps([0,1,2,3]));i.isConnected&&r===T&&N(i,e.jsx(n,{sequences:[{text:o}],as:"span",autoLoop:!1,typingSpeed:24,naturalVariance:!1,typos:!1,className:"rw-typewriter",textClassName:"rw-typewriter-text"}))}catch{V=""}}}const l=document.getElementById("rw-topo");if(l){const o=t.config.background.type==="topo"&&!t.wallpaperOff;if(l.hidden=!o,o)try{const{default:n}=await P(async()=>{const{default:a}=await import("./assets/topo-background-C_CeHY9j.js");return{default:a}},__vite__mapDeps([4,1,3]));l.isConnected&&r===T&&N(l,e.jsx(n,{className:"rw-topo-canvas",children:null,speed:t.config.motion.enabled&&t.config.motion.ambient?t.config.motion.speed*.18:0,labels:!1,interactive:!1}))}catch{l.hidden=!0}else Q(l)}}window.ShopUI={enhance:pt,cleanup:Q,checkout:(t,r)=>N(t,e.jsx(it,{...r})),devices:(t,r)=>N(t,e.jsx(ot,{...r})),transfer:(t,r)=>N(t,e.jsx(lt,{...r})),receipt:(t,r)=>N(t,e.jsx(dt,{...r}))};window.dispatchEvent(new Event("shop:ui-ready"));async function ft(){var o;if(!document.body.classList.contains("sb-admin"))return;const t=document.querySelector("main");if(!t)return;const r=location.pathname==="/settings",i=Array.from(t.querySelectorAll("h2,h3")).filter(n=>{var a;return((a=n.textContent)==null?void 0:a.trim())&&!n.closest("dialog,.modal")&&(r||!n.closest(".hidden"))}).slice(0,60).map((n,a)=>{const c=n.closest("section,form")||n,d=c.id||(c.id="rw-section-"+a),m=c.closest(".tab-content");return{id:d,title:n.textContent.trim(),element:c,activate:m?()=>{var x;return(x=document.querySelector('#settings-nav [data-tab="'+m.id.replace(/^tab-/,"")+'"]'))==null?void 0:x.click()}:void 0}}).filter((n,a,c)=>c.findIndex(d=>d.id===n.id)===a);if(i.length>2){const n=document.createElement("div");t.append(n),N(n,e.jsx(ut,{sections:i}))}if(location.pathname==="/settings"&&i.length){const n=document.createElement("div");t.prepend(n),N(n,e.jsx(ht,{sections:i}))}const l=document.getElementById("incomeChart");if(l)try{const n=document.createElement("div");n.className="rw-chart-summary",(o=l.parentElement)==null||o.after(n);const{LineSparkline:a}=await P(async()=>{const{LineSparkline:x}=await import("./assets/sparkline-Qqv9x8YG.js");return{LineSparkline:x}},__vite__mapDeps([5,1,2,3])),c=new WeakMap,d=()=>{var w;if(document.hidden||!n.isConnected)return;X();const x=[...document.querySelectorAll("[data-rw-chart]"),n];for(const h of x){const k=h===n?l:document.getElementById(h.dataset.rwChart||""),j=Object.values(((w=window.Chart)==null?void 0:w.instances)||{}).find(_=>_.canvas===k);if(!j)continue;const g=Math.max(0,...j.data.datasets.map(_=>_.data.length)),y=Array.from({length:g},(_,E)=>j.data.datasets.reduce((A,S)=>A+(typeof S.data[E]=="number"?S.data[E]:0),0)),b=JSON.stringify(y);if(b===c.get(h))continue;c.set(h,b);const C=y.length>1?e.jsx(a,{data:y.map(_=>({value:_})),dataKey:"value",height:h===n?32:28,width:h===n?160:64,color:"currentColor",animate:!1}):null;N(h,h===n?e.jsxs("div",{className:"rw-chart-summary-inner",children:[e.jsx("span",{children:"Динамика за выбранный период"}),C||e.jsx("span",{children:"Недостаточно данных"})]}):C)}};d();const m=setInterval(d,2e3);window.addEventListener("pagehide",()=>clearInterval(m),{once:!0})}catch{}}ft();
