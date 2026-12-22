"""Public shop presentation, isolated from seller identity and payout details."""
from urllib.parse import urlsplit

FIELDS = ('shop_logo_url', 'shop_banner_url', 'shop_description')


def image_url(value):
    if not isinstance(value, str) or len(value) > 2048:
        raise ValueError('Invalid shop image URL')
    if not value:
        return ''
    try:
        parsed = urlsplit(value)
        valid = (parsed.scheme == 'https' and parsed.hostname
                 and not parsed.username and not parsed.password
                 and not any(c.isspace() or ord(c) < 32 for c in value))
    except ValueError:
        valid = False
    if not valid:
        raise ValueError('Shop images must use HTTPS')
    return value


def read(con, seller_id, public=True):
    row = con.execute(
        'SELECT id,shop_name,shop_category,store_type,status,seller_status,'
        'shop_logo_url,shop_banner_url,shop_description FROM users WHERE id=? AND role=?',
        (seller_id, 'seller')).fetchone()
    if not row or (public and (row['status'] != 'active' or row['seller_status'] != 'approved')):
        raise ValueError('Shop not available')
    return {key: row[key] or '' for key in ('id', 'shop_name', 'shop_category', 'store_type', *FIELDS)}


def save(con, seller_id, data):
    read(con, seller_id, public=False)
    values = {}
    for field in FIELDS:
        if field not in data:
            continue
        value = data[field]
        if field == 'shop_description':
            if not isinstance(value, str) or len(value) > 500:
                raise ValueError('Shop description must contain at most 500 characters')
            value = value.strip()
        else:
            value = image_url(value)
        values[field] = value
    if not values:
        raise ValueError('No shop branding supplied')
    con.execute('UPDATE users SET ' + ','.join(k + '=?' for k in values) + ' WHERE id=?',
                (*values.values(), seller_id))
    return read(con, seller_id, public=False)
