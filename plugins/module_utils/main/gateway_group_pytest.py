import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    pytest_mock_http_responses, MockAnsibleModule, AnsibleError
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.gateway_group_testdata import \
    Testdata_26_7_11 as GatewayGroupTestdata

PARAMS = dict(
    name='ANSIBLE_TEST_1_1', description='', trigger='down', pool_opts='',
    tier1=['WAN_GW', 'WAN2_GW'], tier2=[], tier3=[], tier4=[], tier5=[],
    match_fields=['name'], state='present', reload=True,
)


def _mock(mocker, **kwargs) -> GatewayGroupTestdata:
    testdata = GatewayGroupTestdata(**kwargs)
    pytest_mock_http_responses(mocker=mocker, handler=testdata)
    return testdata


def _run(params: dict, check_mode: bool = False) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.gateway_group import GatewayGroup

    module = MockAnsibleModule()
    module.params.update(params)
    module.check_mode = check_mode
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    module_wrapper(GatewayGroup(module=module, result=result))
    return result


def test_gateway_group_existing_unchanged(mocker):
    testdata = _mock(mocker)
    result = _run(PARAMS)
    assert not result['changed']
    assert len(testdata.mutations()) == 0


def test_gateway_group_add(mocker):
    testdata = _mock(mocker, groups=[])
    params = {**PARAMS, 'name': 'ANSIBLE_TEST_1_2'}

    result = _run(params)
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['add', 'reconfigure']
    posted = testdata.mutations()[0][1]
    assert posted['name'] == 'ANSIBLE_TEST_1_2'
    assert posted['item'] == 'WAN2_GW,WAN_GW'
    assert posted['trigger'] == 'down'
    assert posted['poolopts'] == ''
    entry = testdata.group_by_name('ANSIBLE_TEST_1_2')
    assert testdata.selected(entry['item']) == ['WAN_GW', 'WAN2_GW']

    result = _run(params)
    assert not result['changed']
    assert len(testdata.mutations()) == 2


@pytest.mark.parametrize('changed', [
    {'trigger': 'downloss'},
    {'pool_opts': 'round-robin'},
    {'tier1': ['WAN_GW']},
    {'tier2': ['LAN_GW']},
    {'description': 'new description'},
])
def test_gateway_group_change_fields(mocker, changed: dict):
    testdata = _mock(mocker)
    result = _run({**PARAMS, **changed})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['set', 'reconfigure']
    assert len(testdata.state) == 1

    result = _run({**PARAMS, **changed})
    assert not result['changed']
    assert len(testdata.mutations()) == 2


def test_gateway_group_rename_matches_by_name(mocker):
    # with the default match_fields a different name is a different group
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'name': 'ANSIBLE_TEST_1_2'})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['add', 'reconfigure']
    assert len(testdata.state) == 2


def test_gateway_group_match_by_description(mocker):
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.gateway_group_testdata import GROUP_1

    testdata = _mock(mocker, groups=[{**GROUP_1, 'name': 'GRP_X', 'descr': 'ANSIBLE_TEST_DESC'}])
    params = {**PARAMS, 'name': 'GRP_X', 'match_fields': ['description'], 'description': 'ANSIBLE_TEST_DESC'}

    result = _run(params)
    assert not result['changed']

    result = _run({**params, 'tier1': ['WAN_GW']})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['set', 'reconfigure']
    assert testdata.selected(testdata.group_by_name('GRP_X')['item']) == ['WAN_GW']


@pytest.mark.parametrize('name', ['invalid name!', 'toolongname' * 4])
def test_gateway_group_invalid_name(mocker, name: str):
    testdata = _mock(mocker)
    with pytest.raises(AnsibleError):
        _run({**PARAMS, 'name': name})

    assert len(testdata.mutations()) == 0


def test_gateway_group_check_mode(mocker):
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'trigger': 'downloss'}, check_mode=True)
    assert result['changed']
    assert len(testdata.mutations()) == 0


def test_gateway_group_delete_and_rerun(mocker):
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'state': 'absent'})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['del', 'reconfigure']
    assert testdata.state == {}

    result = _run({**PARAMS, 'state': 'absent'})
    assert not result['changed']
    assert len(testdata.mutations()) == 2


def test_gateway_group_reload_false(mocker):
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'trigger': 'downloss', 'reload': False})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['set']


def test_gateway_group_list(mocker):
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.gateway_group import GatewayGroup

    _mock(mocker)
    module = MockAnsibleModule()
    module.params.update(PARAMS)
    entries = GatewayGroup(module=module, result={'changed': False, 'diff': {'before': {}, 'after': {}}}).get_existing()

    assert len(entries) == 1
    entry = entries[0]
    assert entry['name'] == 'ANSIBLE_TEST_1_1'
    assert entry['description'] == ''
    assert entry['trigger'] == 'down'
    assert entry['pool_opts'] == ''
    assert entry['tier1'] == ['WAN2_GW', 'WAN_GW']
    assert entry['tier2'] == []


def test_gateway_group_list_empty(mocker):
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.gateway_group import GatewayGroup

    _mock(mocker, groups=[])
    module = MockAnsibleModule()
    module.params.update(PARAMS)
    entries = GatewayGroup(module=module, result={'changed': False, 'diff': {'before': {}, 'after': {}}}).get_existing()

    assert entries == []
