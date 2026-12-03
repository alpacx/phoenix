"""Browser regression against the disposable Rust ui_harness (HTTPS, test password only).

Run in the Playwright container with `--network container:<harness>` after
`ui_harness.py start`; PHOENIX_TEST_PASSWORD is the harness test password.
"""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = 'https://127.0.0.1:8443'
engine = os.environ.get('PHOENIX_BROWSER', 'chromium')
assert engine in ('chromium', 'webkit', 'firefox')
password = os.environ['PHOENIX_TEST_PASSWORD']
output = Path('results/linux/ui-review') / engine
output.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    browser = getattr(p, engine).launch(headless=True)
    # Disposable self-signed harness certificate only; never the device certificate.
    page = browser.new_page(ignore_https_errors=True, viewport={'width': 1440, 'height': 1000})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    # Records whether #login is ever visible during a page load (also when it is
    # parsed visible, before any script runs).
    page.add_init_script('''window.__loginShown=false;new MutationObserver(()=>{const l=document.getElementById('login');
      if(l&&!l.hidden)window.__loginShown=true;}).observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['hidden']});''')
    page.goto(BASE)
    expect(page.locator('#login-credential-label')).to_have_text('Password')
    page.locator('#token').fill(password)
    page.locator('#login-form button').click()
    expect(page.locator('#app')).to_be_visible()
    expect(page.locator('#connection-badge')).to_contain_text('Traffico bloccato')
    page.screenshot(path=str(output / 'desktop.png'), full_page=True)
    page.locator('nav a[href="#firewall"]').click()
    page.locator('#add-rule').click()
    page.locator('#rule-form [name="name"]').fill('Browser review <safe>')
    page.locator('#rule-form button[type="submit"]').click()
    expect(page.locator('#save-bar')).to_be_visible()
    page.locator('#save-policy').click()
    expect(page.locator('#save-bar')).to_be_hidden()
    expect(page.locator('#rules-list')).to_contain_text('Browser review <safe>')
    page.reload()
    expect(page.locator('#rules-list')).to_contain_text('Browser review <safe>')
    assert page.evaluate('window.__loginShown') is False, 'login flashed while reloading a signed-in page'
    page.locator('[data-delete="rules"]').click()
    page.locator('#save-policy').click()
    expect(page.locator('#save-bar')).to_be_hidden()
    page.locator('nav a[href="#forwarding"]').click()
    page.locator('#add-forward').click()
    for name, value in {'name': 'Browser forwarding', 'external_port': '8089', 'internal_port': '80', 'target': '192.168.9.20'}.items():
        page.locator('#forward-form [name="' + name + '"]').fill(value)
    page.locator('#forward-form button[type="submit"]').click()
    page.locator('#save-policy').click()
    expect(page.locator('#save-bar')).to_be_hidden()
    expect(page.locator('#forwards-list')).to_contain_text('Browser forwarding')
    page.locator('[data-delete="forwards"]').click()
    page.locator('#save-policy').click()
    expect(page.locator('#save-bar')).to_be_hidden()
    page.route('**/api/v1/status', lambda route: route.abort())
    page.evaluate('poll()')
    expect(page.locator('#offline-banner')).to_be_visible()
    page.unroute('**/api/v1/status')
    page.evaluate('poll()')
    expect(page.locator('#offline-banner')).to_be_hidden()
    for target in ('forwarding', 'nord', 'vpn', 'network', 'system'):
        page.goto(BASE + '/#' + target)
        expect(page.locator('#page-' + target)).to_be_visible()
    # Extended WireGuard import (Linux capability): help text, and a rejected
    # profile reports its specific reason without touching the gateway state.
    page.goto(BASE + '/#vpn')
    expect(page.locator('#wg-help')).to_contain_text('anche con più [Peer]')
    expect(page.locator('#wg-peers-card')).to_be_hidden()
    duplicate_peers = ('[Interface]\nPrivateKey = AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=\nAddress = 10.5.0.2/32\n'
                 '[Peer]\nPublicKey = ICEiIyQlJicoKSorLC0uLzAxMjM0NTY3ODk6Ozw9Pj8=\nEndpoint = 192.0.2.20:51820\nAllowedIPs = 0.0.0.0/0\n'
                 '[Peer]\nPublicKey = ICEiIyQlJicoKSorLC0uLzAxMjM0NTY3ODk6Ozw9Pj8=\nEndpoint = 192.0.2.21:51820\nAllowedIPs = 0.0.0.0/0\n')
    page.locator('#wg-profile').fill(duplicate_peers)
    page.locator('#wg-form [type=submit]').click()
    page.locator('#confirm-ok').click()
    expect(page.locator('#notice')).to_contain_text('stessa chiave pubblica')
    expect(page.locator('#wg-profile')).not_to_have_value('')
    page.locator('#wg-profile').fill('')
    # Peer list (multi-peer profiles): status augmented in the browser only.
    peers = [
        {'group': 0, 'public_key_fingerprint': 'AQEBAQEB…', 'endpoint': '192.0.2.20:51999', 'address': None,
         'allowed_ips': ['0.0.0.0/0'], 'active': False, 'latest_handshake_age_s': None, 'connected': False},
        {'group': 1, 'public_key_fingerprint': 'AgICAgIC…', 'endpoint': '<b>site</b>.example:51821', 'address': '192.0.2.21',
         'allowed_ips': ['10.88.0.0/24'], 'active': True, 'latest_handshake_age_s': None, 'connected': False},
        {'group': 0, 'public_key_fingerprint': 'AwMDAwMD…', 'endpoint': '192.0.2.20:51820', 'address': '192.0.2.20',
         'allowed_ips': ['0.0.0.0/0'], 'active': True, 'latest_handshake_age_s': 4, 'connected': True},
    ]
    def with_peers(route):
        response = route.fetch()
        body = response.json()
        body.update(provider='wireguard', peers=peers)
        route.fulfill(response=response, json=body)
    page.route('**/api/v1/vpn', with_peers)
    page.evaluate('poll()')
    card = page.locator('#wg-peers-card')
    expect(card).to_be_visible()
    expect(page.locator('#wg-peers .rule-item')).to_have_count(3)
    for text in ('Riserva', 'Senza handshake', 'Attivo', 'handshake 0m 4s fa', '<b>site</b>.example:51821 · 192.0.2.21'):
        expect(card).to_contain_text(text)
    assert page.locator('#wg-peers b').count() == 0, 'peer fields must be rendered as text'
    page.unroute('**/api/v1/vpn')
    page.evaluate('poll()')
    expect(card).to_be_hidden()
    # Post-quantum (Rosenpass): the harness has no daemon, so the option stays
    # hidden; with the capability mocked it appears, and a wrong key file is
    # refused in the browser before anything reaches the gateway.
    expect(page.locator('#pq-box')).to_be_hidden()
    expect(page.locator('#pq-card')).to_be_hidden()
    def with_pq_capability(route):
        response = route.fetch()
        route.fulfill(response=response, json={**response.json(), 'pq_rosenpass': True})
    page.route('**/api/v1/capabilities', with_pq_capability)
    page.evaluate('loadCapabilities()')
    expect(page.locator('#pq-box')).to_be_visible()
    expect(page.locator('#pq-fields')).to_be_hidden()
    page.locator('#pq-enabled').check(force=True)
    expect(page.locator('#pq-fields')).to_be_visible()
    uploads = []
    page.on('request', lambda r: uploads.append(r.url) if r.url.endswith('/api/v1/vpn/pq/peer-key') else None)
    page.locator('#wg-profile').fill(duplicate_peers)
    page.locator('#pq-endpoint').fill('192.0.2.20:9999')
    page.locator('#pq-server-key').set_input_files(files=[{'name': 'server.pk', 'mimeType': 'application/octet-stream', 'buffer': b'short'}])
    page.locator('#wg-form [type=submit]').click()
    page.locator('#confirm-ok').click()
    expect(page.locator('#notice')).to_contain_text('524160 byte')
    expect(page.locator('#wg-profile')).not_to_have_value('')
    assert not uploads, uploads
    page.locator('#wg-profile').fill('')
    page.locator('#pq-enabled').uncheck(force=True)
    expect(page.locator('#pq-fields')).to_be_hidden()
    page.unroute('**/api/v1/capabilities')
    page.evaluate('loadCapabilities()')
    expect(page.locator('#pq-box')).to_be_hidden()
    pq = {'endpoint': '<b>pq</b>.example:9999', 'available': True, 'state': 'exchanged', 'key_age_s': 42, 'exchanges': 3,
          'gateway_key_fingerprint': '0011223344556677', 'peer_key_fingerprint': '8899aabbccddeeff'}
    def with_pq(route):
        response = route.fetch()
        route.fulfill(response=response, json={**response.json(), 'provider': 'wireguard', 'pq': pq})
    page.route('**/api/v1/vpn', with_pq)
    page.evaluate('poll()')
    pq_card = page.locator('#pq-card')
    expect(pq_card).to_be_visible()
    expect(page.locator('#pq-state')).to_have_text('Chiave post-quantum attiva')
    for text in ('Endpoint <b>pq</b>.example:9999', 'chiave applicata 0m 42s fa', '3 scambi', 'server 8899aabbccddeeff',
                 'Phoenix 0011223344556677', 'nessun ripiego'):
        expect(pq_card).to_contain_text(text)
    assert page.locator('#pq-card b').count() == 0, 'post-quantum fields must be rendered as text'
    page.unroute('**/api/v1/vpn')
    page.evaluate('poll()')
    expect(pq_card).to_be_hidden()
    # Remote access: the harness runs the real worker, so the WireGuard server
    # comes up on phsrv0 inside the disposable container. Leave it off and
    # without devices for the next engine.
    page.goto(BASE + '/#vpn')
    page.locator('#page-vpn [data-remote-tab]').click()
    expect(page.locator('#page-remote')).to_be_visible()
    expect(page.locator('nav a[data-page="vpn-group"]')).to_have_attribute('aria-current', 'page')
    expect(page.locator('#server-state')).to_have_text('Spento')
    expect(page.locator('#server-peers')).to_contain_text('Nessun dispositivo')
    expect(page.locator('#server-peer-pq-row')).to_be_hidden()
    page.locator('#server-port').fill('8443')
    page.locator('#server-form [type=submit]').click()
    expect(page.locator('#notice')).to_contain_text('diversa da 8443')
    page.locator('#server-port').fill('51820')
    page.locator('#server-endpoint').fill('vpn.example.org')
    page.locator('#server-enabled').check(force=True)
    page.locator('#server-form [type=submit]').click()
    expect(page.locator('#server-state')).to_have_text('Attivo · UDP 51820')
    expect(page.locator('#server-error')).to_be_hidden()
    page.locator('#server-peer-name').fill('Portatile <b>x</b>')
    page.locator('#server-peer-exit').check(force=True)
    page.locator('#server-peer-form [type=submit]').click()
    config_card = page.locator('#server-config-card')
    expect(config_card).to_be_visible()
    config = page.locator('#server-config').input_value()
    for line in ('PrivateKey = ', 'Address = 10.97.0.2/32', 'DNS = 1.1.1.1', 'Endpoint = vpn.example.org:51820', 'AllowedIPs = 0.0.0.0/0'):
        assert line in config, (line, config.replace(config.split('PrivateKey = ')[-1].split('\n')[0], '<redacted>'))
    with page.expect_download() as download:
        page.locator('#server-config-download').click()
    assert download.value.suggested_filename == 'phx-Portatile-b.conf', download.value.suggested_filename
    assert Path(download.value.path()).read_text() == config
    page.locator('#server-config-close').click()
    expect(config_card).to_be_hidden()
    expect(page.locator('#server-config')).to_have_value('')
    peers = page.locator('#server-peers')
    expect(peers).to_contain_text('Portatile <b>x</b>')
    expect(peers).to_contain_text('Mai collegato')
    assert page.locator('#server-peers b').count() == 0, 'device names must be rendered as text'
    page.locator('#server-peer-name').fill('portatile <B>X</B>')
    page.locator('#server-peer-form [type=submit]').click()
    expect(page.locator('#notice')).to_contain_text('Esiste già')
    own = __import__('base64').b64encode(os.urandom(32)).decode()  # public key only, random
    page.locator('#server-peer-name').fill('PC')
    page.locator('#server-peer-lan').uncheck(force=True)
    page.locator('#server-peer-key').fill(own)
    page.locator('#server-peer-form [type=submit]').click()
    expect(config_card).to_be_visible()
    config = page.locator('#server-config').input_value()
    assert '# PrivateKey = ' in config and 'AllowedIPs = 10.97.0.1/32\n' in config and 'DNS' not in config, config
    page.locator('#server-config-close').click()
    page.locator('#server-peers .rule-item').first.locator('input[type=checkbox]').nth(1).uncheck(force=True)
    page.wait_for_function("api('server').then(v=>v.peers[0].exit===false)")
    for remaining in (1, 0):
        page.locator('#server-peers .rule-item').first.get_by_role('button', name='Rimuovi').click()
        page.locator('#confirm-ok').click()
        expect(page.locator('#server-peers .rule-item')).to_have_count(remaining)
    expect(peers).to_contain_text('Nessun dispositivo')
    page.locator('#server-enabled').uncheck(force=True)
    page.locator('#server-form [type=submit]').click()
    page.locator('#confirm-ok').click()
    expect(page.locator('#server-state')).to_have_text('Spento')
    # Without the capability (ESP32, network not initialized) the tab is hidden.
    def without_server(route):
        response = route.fetch()
        route.fulfill(response=response, json={**response.json(), 'vpn_server': False})
    page.route('**/api/v1/capabilities', without_server)
    page.goto(BASE + '/#nord')
    page.evaluate('loadCapabilities()')
    expect(page.locator('#page-nord [data-remote-tab]')).to_be_hidden()
    page.unroute('**/api/v1/capabilities')
    # Post-quantum devices, mocked: rendered as text, wrong key files refused
    # in the browser.
    remote = {'enabled': True, 'up': True, 'port': 51820, 'pq_port': 9999, 'endpoint': '', 'dns': '1.1.1.1', 'error': 'pq_daemon_stopped',
              'public_key': 'A' * 43 + '=', 'max_peers': 32, 'pq': {'available': True, 'running': False, 'gateway_key_fingerprint': '0011223344556677'},
              'peers': [{'id': 1, 'name': '<i>Phoenix 2</i>', 'public_key': 'B' * 43 + '=', 'lan': True, 'exit': True, 'pq': True,
                         'address': '10.97.0.2', 'latest_handshake_age_s': 12, 'connected': True, 'rx_bytes': 1536, 'tx_bytes': 5 * 1024 * 1024,
                         'endpoint': '192.0.2.7:40000', 'pq_status': {'state': 'exchanged', 'key_age_s': 30, 'exchanges': 4, 'peer_key_fingerprint': '8899aabbccddeeff'}}]}
    def with_remote(route):
        if route.request.method == 'GET':
            route.fulfill(json=remote)
        else:
            route.continue_()
    def with_pq_server(route):
        response = route.fetch()
        route.fulfill(response=response, json={**response.json(), 'pq_rosenpass': True})
    page.route('**/api/v1/server', with_remote)
    page.route('**/api/v1/capabilities', with_pq_server)
    page.goto(BASE + '/#remote')
    page.evaluate('loadCapabilities()')
    assert page.evaluate("document.querySelector('#page-nord [data-remote-tab]').hidden") is False
    expect(peers).to_contain_text('<i>Phoenix 2</i>')
    page.screenshot(path=str(output / 'remote.png'), full_page=True)
    for text in ('Collegato', '10.97.0.2 · reti Phoenix e Internet', 'ricevuti 1.5 KB, inviati 5.0 MB', 'da 192.0.2.7:40000',
                 'Post-quantum attivo', 'chiave applicata 0m 30s fa · 4 scambi · dispositivo 8899aabbccddeeff'):
        expect(peers).to_contain_text(text)
    assert page.locator('#server-peers i').count() == 0, 'device names must be rendered as text'
    expect(page.locator('#server-error')).to_contain_text('Rosenpass')
    expect(page.locator('#server-peer-pq-row')).to_be_visible()
    expect(page.locator('#server-pq-box')).to_be_visible()
    expect(page.locator('#server-pq-help')).to_contain_text('0011223344556677')
    key_uploads = []
    page.on('request', lambda r: key_uploads.append(r.url) if '/api/v1/server/pq-key' in r.url else None)
    page.locator('#server-peers input[type=file]').set_input_files(files=[{'name': 'device.pk', 'mimeType': 'application/octet-stream', 'buffer': b'short'}])
    expect(page.locator('#notice')).to_contain_text('524160 byte')
    assert not key_uploads, key_uploads
    page.goto(BASE + '/#network')
    expect(page.locator('#save-uplink')).to_be_disabled()
    page.locator('[data-action="direct"]').click()
    page.locator('#confirm-cancel').click()
    expect(page.locator('#connection-badge')).to_contain_text('Traffico bloccato')
    for width in (390, 320):
        page.set_viewport_size({'width': width, 'height': 844})
        for target in ('overview', 'firewall', 'forwarding', 'nord', 'vpn', 'remote', 'network', 'system'):
            page.goto(BASE + '/#' + target)
            expect(page.locator('#page-' + target)).to_be_visible()
            sizes = page.evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth})')
            assert sizes['scroll'] <= sizes['width'] + 1, (width, target, sizes)
        page.goto(BASE + '/#nord')
        page.screenshot(path=str(output / f'mobile-{width}.png'), full_page=True)
        page.goto(BASE + '/#remote')
        expect(peers).to_contain_text('Phoenix 2')
        page.screenshot(path=str(output / f'mobile-remote-{width}.png'), full_page=True)
    page.unroute('**/api/v1/server')
    page.unroute('**/api/v1/capabilities')
    page.goto(BASE + '/#system')
    page.evaluate("document.getElementById('wifi-password').value='fictitious-only'")
    page.locator('#logout-system').click()
    expect(page.locator('#wifi-password')).to_have_value('')
    expect(page.locator('#login')).to_be_visible()
    # One failure per engine; the next successful login resets the counter,
    # so three engines never reach the 3-failure lockout.
    page.locator('#token').fill('wrong-test-password')
    page.locator('#login-form button').click()
    expect(page.locator('#login-error')).not_to_be_empty()
    expect(page.locator('#app')).to_be_hidden()
    assert not errors, errors
    print(json.dumps({'browser': engine, 'pages': 8, 'widths': [1440, 390, 320], 'policy_roundtrip': True,
                      'forwarding_roundtrip': True, 'reload_without_login_flash': True, 'wireguard_import_rejection': True, 'peer_list': True, 'post_quantum_ui': True, 'remote_access': True, 'offline_recovery': True, 'logout_invalid_login': True,
                      'javascript_errors': errors}))
    browser.close()
