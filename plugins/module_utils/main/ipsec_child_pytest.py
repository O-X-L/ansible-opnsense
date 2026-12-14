import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import BaseModule
from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.ipsec_child import Child


@pytest.fixture
def child(mocker):
    mocker.patch.object(BaseModule, '__init__', return_value=None)
    instance = Child(module=None, result={}, session=None, fail=None)
    instance.m = mocker.Mock()
    instance.m.fail_json.side_effect = AssertionError
    instance.p = {
        'state': 'present',
        'connection': 'TEST_CONN',
        'local_net': ['10.0.0.0/24'],
        'remote_net': ['10.0.1.0/24'],
    }
    instance.r = {'diff': {'before': {}, 'after': {}}}
    instance.existing_entries = None
    instance.existing_conns = {'conn-uuid': {'description': 'TEST_CONN'}}
    return instance


def test_check_resolves_connection_before_matching_and_diff_uses_name(mocker, child):
    calls = []

    def call_search():
        calls.append('_call_search')
        return {}

    def find_single_link(**kwargs):
        calls.append('find_single_link')
        assert kwargs['fail'] is True
        child.p['connection'] = 'conn-uuid'

    def base_check():
        calls.append('_base_check')
        child.r['diff']['before'] = {'connection': 'conn-uuid'}
        child.r['diff']['after'] = {'connection': 'conn-uuid'}

    mocker.patch.object(child, '_call_search', side_effect=call_search)
    mocker.patch.object(child, 'find_single_link', side_effect=find_single_link)
    mocker.patch.object(child, '_base_check', side_effect=base_check)

    child.check()

    assert calls == ['_call_search', 'find_single_link', '_base_check']
    assert child.r['diff']['before']['connection'] == 'TEST_CONN'
    assert child.r['diff']['after']['connection'] == 'TEST_CONN'


def test_check_missing_connection_is_nonfatal_when_absent(mocker, child):
    child.p['state'] = 'absent'
    child.p.pop('local_net')
    child.p.pop('remote_net')
    find_kwargs = {}

    def find_single_link(**kwargs):
        find_kwargs.update(kwargs)

    mocker.patch.object(child, '_call_search', return_value={})
    mocker.patch.object(child, 'find_single_link', side_effect=find_single_link)
    mocker.patch.object(child, '_base_check')

    child.check()

    assert find_kwargs['fail'] is False
