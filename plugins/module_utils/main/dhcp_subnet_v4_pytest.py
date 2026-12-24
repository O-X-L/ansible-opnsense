import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.dhcp_subnet_v4 import SubnetV4
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import MockAnsibleModule

ORDERED_OPTIONS = {
    'gateway': 'routers',
    'dns': 'domain_name_servers',
    'domain_search': 'domain_search',
    'ntp_servers': 'ntp_servers',
    'time_servers': 'time_servers',
}
WANTED = ['192.168.10.2', '1.1.1.1']
REVERSED = WANTED[::-1]


def _apply_subnet(mocker, params: dict, existing: dict = None, check_mode: bool = False):
    """Runs the module; 'existing' are the ordered options on the firewall, None if there is no subnet yet."""
    module = MockAnsibleModule()
    module.check_mode = check_mode
    module.params.update({
        'subnet': '192.168.10.0/24', 'description': 'LAN', 'pools': ['192.168.10.100-192.168.10.200'],
        'auto_options': False, 'routes': '', 'domain': '', 'next_server': '', 'tftp_server': '', 'tftp_file': '',
        'v6_only_preferred': None, 'match_fields': ['subnet'], 'state': 'present', 'reload': False,
        **{field: [] for field in ORDERED_OPTIONS},
        **params,
    })
    session = mocker.Mock()
    session.post.return_value = {
        'rows': [] if existing is None else [{'uuid': 'subnet-1', 'subnet': '192.168.10.0/24'}],
    }
    session.get.return_value = {'subnet4': {
        'subnet': '192.168.10.0/24', 'description': 'LAN', 'pools': '192.168.10.100-192.168.10.200',
        'option_data_autocollect': '0', 'next_server': '',
        'option_data': {
            'static_routes': '', 'domain_name': '', 'tftp_server_name': '', 'boot_file_name': '',
            'v6_only_preferred': '',
            **{
                option: {value: {'value': value, 'selected': 1} for value in (existing or {}).get(field) or ['']}
                for field, option in ORDERED_OPTIONS.items()
            },
        },
    }}

    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    module_wrapper(SubnetV4(module=module, result=result, session=session))
    requests = [call.kwargs['cnf'] for call in session.post.call_args_list]
    return result, [request for request in requests if request['command'] != 'search_subnet']


@pytest.mark.parametrize('field, option', ORDERED_OPTIONS.items())
def test_dhcp_subnet_reorder(mocker, field, option):
    result, requests = _apply_subnet(mocker, params={field: WANTED.copy()}, existing={field: REVERSED})

    assert result['changed']
    assert result['diff']['before'][field] == REVERSED
    assert result['diff']['after'][field] == WANTED
    assert [request['command'] for request in requests] == ['set_subnet']
    assert requests[0]['data']['subnet4']['option_data'][option] == '192.168.10.2,1.1.1.1'


def test_dhcp_subnet_reorder_check_mode(mocker):
    result, requests = _apply_subnet(
        mocker, params={'dns': WANTED.copy()}, existing={'dns': REVERSED}, check_mode=True,
    )

    assert result['changed']
    assert result['diff']['before']['dns'] == REVERSED
    assert result['diff']['after']['dns'] == WANTED
    assert not requests


def test_dhcp_subnet_other_change_keeps_order(mocker):
    result, requests = _apply_subnet(
        mocker, params={'dns': WANTED.copy(), 'description': 'Office'}, existing={'dns': WANTED},
    )

    assert result['changed']
    assert result['diff']['before']['dns'] == result['diff']['after']['dns'] == WANTED
    assert requests[0]['data']['subnet4']['option_data']['domain_name_servers'] == '192.168.10.2,1.1.1.1'


def test_dhcp_subnet_clear(mocker):
    result, requests = _apply_subnet(mocker, params={'dns': []}, existing={'dns': WANTED})

    assert result['changed']
    assert result['diff']['before']['dns'] == WANTED
    assert result['diff']['after']['dns'] == []
    assert requests[0]['data']['subnet4']['option_data']['domain_name_servers'] == ''


def test_dhcp_subnet_same_order_is_unchanged(mocker):
    result, requests = _apply_subnet(mocker, params={'dns': WANTED.copy()}, existing={'dns': WANTED})

    assert not result['changed']
    assert result['diff']['before'] == result['diff']['after']
    assert not requests


def test_dhcp_subnet_create(mocker):
    result, requests = _apply_subnet(mocker, params={'dns': WANTED.copy()})

    assert result['changed']
    assert result['diff']['after']['dns'] == WANTED
    assert [request['command'] for request in requests] == ['add_subnet']
    assert requests[0]['data']['subnet4']['option_data']['domain_name_servers'] == '192.168.10.2,1.1.1.1'
