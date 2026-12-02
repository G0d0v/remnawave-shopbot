"""HWID compatibility and failures must never masquerade as an empty list."""
import unittest
from unittest.mock import AsyncMock, Mock, patch

class DeviceTests(unittest.IsolatedAsyncioTestCase):
    async def test_stats_cache_keeps_live_device_count(self):
        from shop_bot.design import public
        from shop_bot.webapp import handlers
        user_id=998877
        key={'key_id':1,'host_name':'local','remnawave_user_uuid':'123'}
        async def live(rows, now): rows[0]['used_ips']=3
        public._stats.pop(user_id,None)
        with patch.object(handlers,'_apply_live_key_stats',live):
            public.schedule_stats(user_id,[dict(key)])
            await public._stats_tasks[user_id]
            rows=[dict(key)]
            public.schedule_stats(user_id,rows)
            self.assertEqual(rows[0]['used_ips'],3)
        public._stats.pop(user_id,None)
    async def test_supported_envelopes(self):
        from shop_bot.modules import remnawave_api as api
        devices = [{'hwid': 'phone-1', 'deviceModel': 'Phone', 'osVersion': 'iOS 18'}]
        for payload in [{'response': {'total': 1, 'devices': devices}}, {'devices': devices}, {'response': devices}, devices]:
            with self.subTest(payload=payload):
                self.assertEqual(api.normalize_device_response(payload), {'total': 1, 'devices': devices})
        self.assertEqual(api.normalize_device_response({'response': {'total': 0, 'devices': []}})['devices'], [])
        for payload in [None, {}, {'response': None}, {'error': 'forbidden'}, {'devices': 'invalid'}]:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                api.normalize_device_response(payload)

    async def test_numeric_id_and_host_are_preserved(self):
        from shop_bot.modules import remnawave_api as api
        response = Mock(status_code=200)
        response.json.return_value = {'response': {'devices': [{'hwid': 'device'}], 'total': 1}}
        with patch.object(api, '_resolve_user_id', AsyncMock(return_value=123)), patch.object(api, '_request_for_host', AsyncMock(return_value=response)) as request:
            result = await api.get_connected_devices_count('legacy-id', host_name='stored-host')
        self.assertEqual(result['total'], 1)
        request.assert_awaited_once_with('stored-host', 'GET', '/api/hwid/devices/123', expected_status=(200, 404))

    async def test_endpoint_uses_owned_key_host_and_reports_failure(self):
        from shop_bot.webapp import handlers
        from shop_bot.modules import remnawave_api as api
        from shop_bot.data_manager import remnawave_repository as repo
        key = {'user_id': 42, 'host_name': 'owned-host', 'remnawave_user_uuid': '123'}
        req = handlers.KeyActionRequest(user_id=42, key_id=7, host_name='untrusted-host')
        with patch.object(handlers, 'get_user', return_value={'telegram_id': 42}), patch.object(repo, 'get_key_by_id', return_value=key), patch.object(api, 'get_connected_devices_count', AsyncMock(return_value=None)) as fetch:
            result = await handlers.api_key_devices(req)
            self.assertFalse(result['ok'])
            self.assertNotIn('devices', result)
            fetch.assert_awaited_once_with('123', host_name='owned-host')
