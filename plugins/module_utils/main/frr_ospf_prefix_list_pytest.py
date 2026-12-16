import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    pytest_mock_http_responses, MockAnsibleModule
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.frr_ospf_prefix_list_testdata import \
    Testdata as OspfPrefixListTestdata


def _mock(mocker, **kwargs) -> OspfPrefixListTestdata:
    testdata = OspfPrefixListTestdata(**kwargs)
    pytest_mock_http_responses(mocker=mocker, handler=testdata)
    return testdata


def _params(**kwargs) -> dict:
    params = dict(
        name='ANSIBLE_TEST_1_1', seq=None, action='permit', network='10.0.0.0/24',
        state='present', enabled=True, reload=True,
    )
    params.update(kwargs)
    return params


def _run(mocker, params: dict, check_mode: bool = False) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.frr_ospf_prefix_list import Prefix

    module = MockAnsibleModule()
    module.params.update(params)
    module.check_mode = check_mode
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    module_wrapper(Prefix(module=module, result=result))
    return result


def test_default_seq_used_when_omitted(mocker):
    testdata = _mock(mocker)

    result = _run(mocker, _params())
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['add', 'reconfigure']
    assert len(testdata.entries_by_name('ANSIBLE_TEST_1_1')) == 1
    assert testdata.entry_by_name_seq('ANSIBLE_TEST_1_1', 10) is not None

    result = _run(mocker, _params())
    assert not result['changed']
    assert len(testdata.mutations()) == 2


def test_multiple_entries_same_name(mocker):
    testdata = _mock(mocker)

    assert _run(mocker, _params(seq=20, network='10.0.0.0/24'))['changed']
    assert _run(mocker, _params(seq=30, network='10.0.1.0/24'))['changed']

    assert len(testdata.entries_by_name('ANSIBLE_TEST_1_1')) == 2
    assert testdata.entry_by_name_seq('ANSIBLE_TEST_1_1', 20)['network'] == '10.0.0.0/24'
    assert testdata.entry_by_name_seq('ANSIBLE_TEST_1_1', 30)['network'] == '10.0.1.0/24'


def test_update_targets_correct_entry(mocker):
    testdata = _mock(mocker)

    _run(mocker, _params(seq=20, network='10.0.0.0/24'))
    _run(mocker, _params(seq=30, network='10.0.1.0/24'))

    result = _run(mocker, _params(seq=20, network='10.0.9.0/24'))
    assert result['changed']

    assert len(testdata.entries_by_name('ANSIBLE_TEST_1_1')) == 2
    assert testdata.entry_by_name_seq('ANSIBLE_TEST_1_1', 20)['network'] == '10.0.9.0/24'
    assert testdata.entry_by_name_seq('ANSIBLE_TEST_1_1', 30)['network'] == '10.0.1.0/24'


def test_absent_without_seq_removes_by_name(mocker):
    testdata = _mock(mocker, entries=[{'name': 'ANSIBLE_TEST_1_1', 'seq': 20, 'network': '10.0.0.0/24'}])

    result = _run(mocker, _params(seq=None, state='absent'))
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['del', 'reconfigure']
    assert testdata.state == {}


def test_absent_with_seq_removes_specific_entry(mocker):
    testdata = _mock(mocker, entries=[
        {'name': 'ANSIBLE_TEST_1_1', 'seq': 20, 'network': '10.0.0.0/24'},
        {'name': 'ANSIBLE_TEST_1_1', 'seq': 30, 'network': '10.0.1.0/24'},
    ])

    result = _run(mocker, _params(seq=20, state='absent'))
    assert result['changed']

    assert len(testdata.entries_by_name('ANSIBLE_TEST_1_1')) == 1
    assert testdata.entry_by_name_seq('ANSIBLE_TEST_1_1', 20) is None
    assert testdata.entry_by_name_seq('ANSIBLE_TEST_1_1', 30) is not None
