/** Adapted for Remnawave SHOP from Kokonut UI (MIT).
 * Authors: Dorian Baffier / Kokonut UI. https://github.com/kokonut-labs/kokonutui
 * The shop supplies all account, order and device data; no demo transactions.
 */
import {KeyRound, Wallet, UserRound} from 'lucide-react';
import {money, type ShopUser} from '../../contract';
export default function AccountCard({user, active, labels}: {user: ShopUser; active: number; labels: Record<string,string>}) {
  return <section className="rw-account rw-surface">
    <div className="rw-account-person"><span className="rw-avatar" aria-hidden="true"><UserRound size={22}/></span><div><h2>{user.name || user.username || labels.profile}</h2><p>{user.username ? '@'+user.username : 'Telegram'} · ID {user.id}</p></div></div>
    <div className="rw-account-stats"><div><Wallet size={16}/><span>{labels.balance}<strong>{money(user.balance)}</strong></span></div><div><KeyRound size={16}/><span>{labels.active}<strong>{active}</strong></span></div></div>
  </section>;
}
