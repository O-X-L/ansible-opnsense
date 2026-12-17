import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.interface_lagg import Lagg
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import MockAnsibleModule


@pytest.mark.parametrize('stored_primary, expected_changed', [('mce1', False), ('mce0', True)])
def test_interface_lagg_primary_member(mocker, stored_primary, expected_changed):
    module = MockAnsibleModule()
    module.params.update(
        device='lagg0', description='WAN', state='present', reload=True,
        members=['mce0', 'mce1'], primary_member=['mce1'], proto='failover',
        lacp_fast_timeout=False, lagghash=['l2'], use_flowid=None, lacp_strict=None, mtu=9000,
    )
    session = mocker.Mock()
    session.get.return_value = {'lagg': {'lagg': {'existing-lagg': {
        'laggif': 'lagg0', 'descr': 'WAN', 'members': 'mce0,mce1',
        'primary_member': {member: {'selected': int(member == stored_primary)} for member in module.params['members']},
        'proto': 'failover', 'lacp_fast_timeout': '0', 'lagghash': 'l2',
        'use_flowid': '', 'lacp_strict': '', 'mtu': '9000',
    }}}}
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}

    module_wrapper(Lagg(module=module, result=result, session=session))

    assert result['changed'] is expected_changed
    requests = [call.kwargs['cnf'] for call in session.post.call_args_list]
    if expected_changed:
        assert [request['command'] for request in requests] == ['set_item', 'reconfigure']
        assert requests[0]['data']['lagg']['primary_member'] == 'mce1'
    else:
        assert not requests
