import ansible_collections.oxlorg.opnsense.plugins.module_utils.main.package as package_mod
from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.package import Package


class _Fail(Exception):
    def __init__(self, msg):
        super().__init__(msg)
        self.msg = msg


class _Module:
    def __init__(self, check_mode=True):
        self.check_mode = check_mode
        self.debug = False

    def fail_json(self, msg):
        raise _Fail(msg)

    def warn(self, msg):
        pass


def _package(action):
    pkg = Package.__new__(Package)
    pkg.p = {'action': action, 'debug': False}
    pkg.n = 'test-pkg'
    return pkg


def test_state_reached_install():
    pkg = _package('install')
    assert pkg._state_reached({'installed': '1', 'locked': '0'}) is True
    assert pkg._state_reached({'installed': '0', 'locked': '0'}) is False
    assert pkg._state_reached(None) is False


def test_state_reached_reinstall():
    pkg = _package('reinstall')
    assert pkg._state_reached({'installed': '1', 'locked': '0'}) is True
    assert pkg._state_reached({'installed': '0', 'locked': '0'}) is False


def test_state_reached_remove():
    pkg = _package('remove')
    assert pkg._state_reached({'installed': '0', 'locked': '0'}) is True
    assert pkg._state_reached(None) is True
    assert pkg._state_reached({'installed': '1', 'locked': '0'}) is False


def test_state_reached_lock():
    pkg = _package('lock')
    assert pkg._state_reached({'installed': '1', 'locked': '1'}) is True
    assert pkg._state_reached({'installed': '1', 'locked': '0'}) is False
    assert pkg._state_reached(None) is False


def test_state_reached_unlock():
    pkg = _package('unlock')
    assert pkg._state_reached({'installed': '1', 'locked': '0'}) is True
    assert pkg._state_reached({'installed': '1', 'locked': '1'}) is False


def test_validate_skips_in_check_mode():
    pkg = _package('install')
    pkg.m = _Module(check_mode=True)

    def _boom():
        raise AssertionError('should not query status in check mode')

    pkg.get_status = _boom
    assert pkg.validate() is None


def test_validate_passes_when_state_reached(monkeypatch):
    pkg = _package('install')
    pkg.m = _Module(check_mode=False)
    pkg.get_status = lambda: {'name': 'test-pkg', 'installed': '1', 'locked': '0'}

    monkeypatch.setattr(package_mod, 'sleep', lambda *args: None)
    assert pkg.validate() is None


def test_validate_fails_when_state_not_reached(monkeypatch):
    pkg = _package('install')
    pkg.m = _Module(check_mode=False)
    pkg.get_status = lambda: None

    monkeypatch.setattr(package_mod, 'sleep', lambda *args: None)
    monkeypatch.setattr(Package, 'VALIDATE_TRIES', 1)

    try:
        pkg.validate()

    except _Fail as error:
        assert 'test-pkg' in error.msg
        return

    raise AssertionError('validate() should have failed for missing package')


def test_check_fails_for_unknown_install_package():
    pkg = _package('install')
    pkg.package_stati = [
        {'name': 'known-pkg', 'version': '1.0', 'installed': '0', 'locked': '0'},
    ]
    pkg.r = {'diff': {'before': {}, 'after': {}}}
    pkg.call_cnf = {}
    pkg.m = _Module(check_mode=False)

    try:
        pkg.check()

    except _Fail as error:
        assert 'test-pkg' in error.msg
        return

    raise AssertionError('check() should have failed for unknown package')
