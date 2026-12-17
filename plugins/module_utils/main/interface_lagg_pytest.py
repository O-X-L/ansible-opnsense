import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.interface_lagg import Lagg
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import MockAnsibleModule


def _apply_lagg(session, lagghash):
    module = MockAnsibleModule()
    module.params.update(
        device='lagg0', description='WAN', state='present', reload=True,
        members=['mce0', 'mce1'], primary_member=['mce1'], proto='failover',
        lacp_fast_timeout=False, lagghash=lagghash, use_flowid=None, lacp_strict=None, mtu=9000,
    )
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    module_wrapper(Lagg(module=module, result=result, session=session))
    return result


def _mock_session(mocker, stored_primary, stored_hash):
    session = mocker.Mock()
    session.get.return_value = {'lagg': {'lagg': {'existing-lagg': {
        'laggif': 'lagg0', 'descr': 'WAN', 'members': 'mce0,mce1',
        'primary_member': {member: {'selected': int(member == stored_primary)} for member in ('mce0', 'mce1')},
        'proto': 'failover', 'lacp_fast_timeout': '0',
        'lagghash': {layer: {'selected': int(layer == stored_hash)} for layer in ('l2', 'l3', 'l4')},
        'use_flowid': '', 'lacp_strict': '', 'mtu': '9000',
    }}}}
    return session


@pytest.mark.parametrize('stored_primary, expected_changed', [('mce1', False), ('mce0', True)])
def test_interface_lagg_primary_member(mocker, stored_primary, expected_changed):
    session = _mock_session(mocker, stored_primary=stored_primary, stored_hash='l2')
    result = _apply_lagg(session, lagghash=['l2'])

    assert result['changed'] is expected_changed
    requests = [call.kwargs['cnf'] for call in session.post.call_args_list]
    if expected_changed:
        assert [request['command'] for request in requests] == ['set_item', 'reconfigure']
        assert requests[0]['data']['lagg']['primary_member'] == 'mce1'
    else:
        assert not requests


@pytest.mark.parametrize('lagghash', [None, []])
def test_interface_lagg_empty_hash(mocker, lagghash):
    session = _mock_session(mocker, stored_primary='mce1', stored_hash='l2')
    assert _apply_lagg(session, lagghash)['changed']
    requests = [call.kwargs['cnf'] for call in session.post.call_args_list]
    assert [request['command'] for request in requests] == ['set_item', 'reconfigure']
    assert requests[0]['data']['lagg']['lagghash'] == ''

    session = _mock_session(mocker, stored_primary='mce1', stored_hash='')
    assert not _apply_lagg(session, lagghash)['changed']
    session.post.assert_not_called()
