import unittest
from unittest.mock import patch

import server
from test_bank_transfer import BankTransferTests


class BrandingRouteTests(BankTransferTests):
    def test_migration_is_repeatable(self):
        with server.connect() as con:
            server.migrate_users(con)
            server.migrate_users(con)
            row=con.execute('SELECT shop_logo_url,shop_banner_url,shop_description FROM users WHERE id=2').fetchone()
            self.assertEqual(tuple(row), ('','',''))

    def test_save_uses_authenticated_shop(self):
        self.user={'id':2,'role':'seller'}
        self.h.seller_branding({'id':1,'seller_id':1,'shop_description':'Bigfoot: oversized shoes and clothing.'})
        self.assertEqual(self.send.call_args.args[2]['shop']['id'],2)
        with server.connect() as con:
            self.assertEqual(con.execute('SELECT shop_description FROM users WHERE id=1').fetchone()[0],'')

    def test_seller_access_required(self):
        with patch.object(self.h,'require_user',side_effect=PermissionError('Seller required')) as guard:
            with self.assertRaises(PermissionError):
                self.h.seller_branding({'shop_description':'No'})
            guard.assert_called_once_with('seller')

    def test_public_hides_sensitive_fields(self):
        self.h.storefront({'seller_id':['2']})
        shop=self.send.call_args.args[2]['shop']
        self.assertNotIn('bank_account_number',shop)
        self.assertNotIn('identity_number',shop)
        self.assertNotIn('email',shop)


def load_tests(loader,tests,pattern):
    return unittest.TestSuite(BrandingRouteTests(name) for name in BrandingRouteTests.__dict__ if name.startswith('test_'))
