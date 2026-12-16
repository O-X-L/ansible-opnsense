import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import BaseModule
from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.dnsmasq_range import Range


@pytest.fixture
def range_mod(mocker):
    mocker.patch.object(BaseModule, '__init__', return_value=None)
    instance = Range(module=None, result={}, session=None)
    instance.m = mocker.Mock()
    instance.m.fail_json.side_effect = AssertionError
    instance.p = {
        'state': 'present',
        'start_addr': '192.168.1.100',
        'ra_mode': [],
        'ra_interval': 60,
        'ra_router_lifetime': 1200,
        'prefix_len': 64,
    }
    instance.r = {'diff': {'before': {}, 'after': {}}}
    return instance


def test_check_clears_ra_fields_for_non_ra_ranges(mocker, range_mod):
    mocker.patch.object(range_mod, '_base_check')
    mocker.patch.object(range_mod, 'find_single_link')

    range_mod.check()

    assert range_mod.p['prefix_len'] == ''
    assert range_mod.p['ra_interval'] == ''
    assert range_mod.p['ra_router_lifetime'] == ''


def test_check_keeps_ra_fields_for_ra_ranges(mocker, range_mod):
    range_mod.p['ra_mode'] = ['ra-stateless']
    mocker.patch.object(range_mod, '_base_check')
    mocker.patch.object(range_mod, 'find_single_link')

    range_mod.check()

    assert range_mod.p['ra_interval'] == 60
    assert range_mod.p['ra_router_lifetime'] == 1200
