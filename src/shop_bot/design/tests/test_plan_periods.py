"""Day subscriptions must reach the VPN API as exact days, never as a month."""
from contextlib import ExitStack
import unittest
from unittest.mock import AsyncMock, patch

from shop_bot.modules.plan_duration import normalize_period, period_label, plan_days


class PeriodTests(unittest.IsolatedAsyncioTestCase):
    def test_exact_days_and_legacy_months(self):
        for days, label in [(1,'1 день'),(7,'7 дней'),(14,'14 дней'),(21,'21 день'),(22,'22 дня')]:
            self.assertEqual(normalize_period(0,days),(0,days))
            self.assertEqual(period_label({'months':0,'duration_days':days}),label)
        self.assertEqual(plan_days({'months':3}),90)
        for months, days in [(0,None),(0,-1),(-1,None),(1,'1.5')]:
            with self.assertRaises(ValueError): normalize_period(months,days)

    async def test_purchase_renewal_and_legacy_fulfillment(self):
        from shop_bot.bot import handlers as bot
        from shop_bot.data_manager import remnawave_repository as repo
        from shop_bot.data_manager import traffic_service
        from shop_bot.modules import remnawave_api
        for action, months, saved_days, snapshot, expected in [
            ('new',0,7,7,7),('extend',0,7,7,7),
            ('extend',3,None,None,90),('extend',0,14,7,7),
        ]:
            with self.subTest(action=action,days=expected),ExitStack() as stack:
                plan={'months':months,'duration_days':saved_days,'price':70,'hwid_limit':1,'traffic_limit_gb':0}
                for name,value in [('check_transaction_exists',False),('get_plan_by_id',plan),('get_user',{'username':'test'}),('get_user_keys',[]),('get_setting',None),('get_seller_external_squad',None),('log_transaction',None),('update_user_stats',None),('get_purchase_success_text','Ready')]:
                    stack.enter_context(patch.object(bot,name,return_value=value))
                for name,value in [('get_key_by_id',{'key_email':'test@bot.local'}),('get_key_by_email',None),('record_key_from_payload',8),('update_key',True),('get_active_key_traffic_purchases',[])]:
                    stack.enter_context(patch.object(repo,name,return_value=value))
                stack.enter_context(patch.object(traffic_service,'sync_key_traffic_limit',AsyncMock()))
                api=stack.enter_context(patch.object(remnawave_api,'create_or_update_key_on_host',AsyncMock(return_value={'client_uuid':'123','expiry_timestamp_ms':2000000000000})))
                metadata={'action':action,'user_id':42,'months':months,'plan_id':1,'price':70,'host_name':'Local','key_id':8,'payment_method':'Balance','payment_id':'local-test'}
                if snapshot: metadata['duration_days']=snapshot
                self.assertTrue(await bot.process_successful_payment(None,metadata))
                self.assertEqual(api.await_args.kwargs['days_to_add'],expected)

    def test_bot_and_legacy_webapp_show_days(self):
        from shop_bot.bot.keyboards import create_plans_keyboard
        from shop_bot.webapp import handlers
        plan={'plan_id':8,'months':0,'duration_days':7,'price':70,'plan_name':'Неделя','is_active':1}
        with patch('shop_bot.bot.keyboards._back_button') as back:
            # Use a real button so aiogram validates the keyboard structure.
            from aiogram.types import InlineKeyboardButton
            back.return_value=InlineKeyboardButton(text='Назад',callback_data='manage_keys')
            self.assertIn('7 дней',create_plans_keyboard([plan],'extend','Local').inline_keyboard[0][0].text)
        with patch.object(handlers,'get_plans_for_host',return_value=[plan]),patch.object(handlers,'get_host',return_value={}),patch.object(handlers,'calculate_webapp_price',return_value=70):
            _,markup=handlers._build_plans_grid_html('Local',None,'plans')
        self.assertIn('7 дней',markup)
        self.assertIn('data-duration-days="7"',markup)
