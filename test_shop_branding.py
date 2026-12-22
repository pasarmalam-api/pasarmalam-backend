import sqlite3
import unittest

import shop_branding


class BrandingTests(unittest.TestCase):
    def setUp(self):
        self.con = sqlite3.connect(':memory:')
        self.con.row_factory = sqlite3.Row
        self.con.execute('CREATE TABLE users (id INTEGER PRIMARY KEY,role TEXT,shop_name TEXT,shop_category TEXT,store_type TEXT,status TEXT,seller_status TEXT,shop_logo_url TEXT DEFAULT "",shop_banner_url TEXT DEFAULT "",shop_description TEXT DEFAULT "",email TEXT,bank_account_number TEXT)')
        self.con.executemany('INSERT INTO users(id,role,shop_name,status,seller_status,email,bank_account_number) VALUES(?,?,?,?,?,?,?)', [
            (1,'seller','Bigfoot','active','approved','private@example.com','private'),
            (2,'seller','Other','active','approved','other@example.com','other'),
            (3,'seller','Pending','active','pending','',''),
            (4,'buyer','Buyer','active','','','')])

    def test_public_allowlist(self):
        data = shop_branding.read(self.con, 1)
        self.assertEqual(data['shop_name'], 'Bigfoot')
        self.assertNotIn('email', data)
        self.assertNotIn('bank_account_number', data)

    def test_public_visibility(self):
        for ident in (3,4,999):
            with self.assertRaises(ValueError):
                shop_branding.read(self.con, ident)
        self.con.execute('UPDATE users SET status="suspended" WHERE id=1')
        with self.assertRaises(ValueError):
            shop_branding.read(self.con, 1)

    def test_shop_isolation_and_description(self):
        shop_branding.save(self.con, 1, {'shop_logo_url':'https://res.cloudinary.com/example/logo.jpg', 'shop_description':'  Shoes, belts and plus-size clothing.  ', 'id':2})
        self.assertEqual(shop_branding.read(self.con,1)['shop_description'], 'Shoes, belts and plus-size clothing.')
        self.assertEqual(shop_branding.read(self.con,2)['shop_logo_url'], '')

    def test_clear_and_partial_update(self):
        shop_branding.save(self.con,1,{'shop_logo_url':'https://example.com/logo.jpg','shop_banner_url':'https://example.com/banner.jpg'})
        result=shop_branding.save(self.con,1,{'shop_logo_url':''})
        self.assertEqual(result['shop_logo_url'],'')
        self.assertTrue(result['shop_banner_url'])

    def test_invalid_input_is_atomic(self):
        for value in ('http://example.com/a','javascript:alert(1)','data:image/svg+xml,x','https://user:pass@example.com/a','https://example.com/a\n',None,123,'x'*2049):
            with self.assertRaises(ValueError):
                shop_branding.save(self.con,1,{'shop_description':'Should not save','shop_logo_url':value})
        self.assertEqual(shop_branding.read(self.con,1)['shop_description'],'')
        with self.assertRaises(ValueError):
            shop_branding.save(self.con,1,{'shop_description':'x'*501})
        with self.assertRaises(ValueError):
            shop_branding.save(self.con,1,{})


if __name__ == '__main__':
    unittest.main()
