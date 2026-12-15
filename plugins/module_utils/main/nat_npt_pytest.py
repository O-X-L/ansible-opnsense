import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    pytest_mock_http_responses, MockAnsibleModule, AnsibleError
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.nat_npt_testdata import \
    Testdata_26_7_11 as NptTestdata, CATEGORIES

# the rule seeded in the testdata, as a user would declare it
PARAMS = dict(
    description='ANSIBLE_TEST_1_1', match_fields=['interface', 'source_net'], state='present', enabled=True,
    reload=True, sequence=100, interface='wan', source_net='fd00:1234::/64', destination_net='',
    track_interface='opt1', log=False, categories=[], uuid=None,
)

PARAMS_STATIC = {
    **PARAMS, 'description': 'ANSIBLE_TEST_1_2', 'source_net': 'fd00:5678::/64',
    'destination_net': '2001:db8:1::/64', 'track_interface': '',
}

CAT_OPS = next(uuid for uuid, name in CATEGORIES.items() if name == 'Ops')


def _mock(mocker, **kwargs) -> NptTestdata:
    testdata = NptTestdata(**kwargs)
    pytest_mock_http_responses(mocker=mocker, handler=testdata)
    return testdata


def _run(params: dict, check_mode: bool = False) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.nat_npt import Npt

    module = MockAnsibleModule()
    module.params.update(params)
    module.check_mode = check_mode
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    module_wrapper(Npt(module=module, result=result))
    return result


def test_nat_npt_existing_rule_unchanged(mocker):
    testdata = _mock(mocker)
    result = _run(PARAMS)
    assert not result['changed']
    assert len(testdata.mutations()) == 0


def test_nat_npt_add_track_interface(mocker):
    testdata = _mock(mocker, rules=[])
    params = {**PARAMS, 'description': 'ANSIBLE_TEST_1_3'}

    result = _run(params)
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['add', 'apply']
    posted = testdata.mutations()[0][1]
    assert posted['interface'] == 'wan'
    assert posted['source_net'] == 'fd00:1234::/64'
    assert posted['destination_net'] == ''
    assert posted['trackif'] == 'opt1'
    assert 'track_interface' not in posted
    entry = testdata.rule_by_descr('ANSIBLE_TEST_1_3')
    assert testdata.selected(entry['trackif']) == ['opt1']

    result = _run(params)
    assert not result['changed']
    assert len(testdata.mutations()) == 2


def test_nat_npt_add_static_prefix(mocker):
    testdata = _mock(mocker)

    result = _run(PARAMS_STATIC)
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['add', 'apply']
    entry = testdata.rule_by_descr('ANSIBLE_TEST_1_2')
    assert entry['destination_net'] == '2001:db8:1::/64'
    assert testdata.selected(entry['trackif']) == ['']

    result = _run(PARAMS_STATIC)
    assert not result['changed']
    assert len(testdata.mutations()) == 2


@pytest.mark.parametrize('changed', [
    {'description': 'ANSIBLE_TEST_RENAMED'},
    {'sequence': 200},
    {'log': True},
    {'destination_net': '2001:db8:2::/64', 'track_interface': ''},
    {'track_interface': 'wan'},
])
def test_nat_npt_change_fields(mocker, changed: dict):
    testdata = _mock(mocker)
    result = _run({**PARAMS, **changed})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['set', 'apply']
    assert len(testdata.state) == 1

    result = _run({**PARAMS, **changed})
    assert not result['changed']
    assert len(testdata.mutations()) == 2


def test_nat_npt_changed_match_field_adds_rule(mocker):
    # with the default match_fields a different internal prefix is a different rule
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'source_net': 'fd00:9999::/64'})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['add', 'apply']
    assert len(testdata.state) == 2


def test_nat_npt_match_by_description(mocker):
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'match_fields': ['description'], 'source_net': 'fd00:9999::/64'})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['set', 'apply']
    assert len(testdata.state) == 1
    assert testdata.rule_by_descr('ANSIBLE_TEST_1_1')['source_net'] == 'fd00:9999::/64'


def test_nat_npt_match_by_uuid(mocker):
    testdata = _mock(mocker)
    uuid = next(iter(testdata.state))
    result = _run({**PARAMS, 'match_fields': ['uuid'], 'uuid': uuid, 'description': 'ANSIBLE_TEST_RENAMED'})
    assert result['changed']
    assert testdata.mutations()[0][0] == 'set'
    assert testdata.state[uuid]['description'] == 'ANSIBLE_TEST_RENAMED'


@pytest.mark.parametrize('params, error', [
    ({'interface': ''}, "'interface'"),
    ({'source_net': ''}, "'source_net'"),
    ({'destination_net': '2001:db8:1::/64'}, "'destination_net' or a 'track_interface'"),
    ({'track_interface': ''}, "'destination_net' or a 'track_interface'"),
])
def test_nat_npt_invalid_params(mocker, params: dict, error: str):
    testdata = _mock(mocker)

    with pytest.raises(AnsibleError, match=error):
        _run({**PARAMS, 'description': 'ANSIBLE_TEST_1_4', 'source_net': 'fd00:4444::/64', **params})

    assert len(testdata.mutations()) == 0


def test_nat_npt_track_interface_not_associated(mocker):
    # server-side validation: the track interface must track the rule interface
    testdata = _mock(mocker)

    with pytest.raises(AnsibleError, match='not associated with the current rule interface'):
        _run({**PARAMS, 'track_interface': 'lan'})

    assert [call[0] for call in testdata.mutations()] == ['set']
    assert testdata.selected(testdata.rule_by_descr('ANSIBLE_TEST_1_1')['trackif']) == ['opt1']


def test_nat_npt_categories(mocker):
    testdata = _mock(mocker)
    params = {**PARAMS, 'categories': ['Ops']}

    result = _run(params)
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['set', 'apply']
    # names are resolved to the uuids of the ModelRelationField
    assert testdata.mutations()[0][1]['categories'] == CAT_OPS
    assert testdata.selected(testdata.rule_by_descr('ANSIBLE_TEST_1_1')['categories']) == [CAT_OPS]

    result = _run(params)
    assert not result['changed']

    result = _run(PARAMS)
    assert result['changed']
    assert testdata.selected(testdata.rule_by_descr('ANSIBLE_TEST_1_1')['categories']) == []


def test_nat_npt_unknown_category(mocker):
    testdata = _mock(mocker)

    with pytest.raises(AnsibleError, match="Unable to resolve rule category 'Nope'"):
        _run({**PARAMS, 'categories': ['Ops', 'Nope']})

    assert len(testdata.mutations()) == 0


def test_nat_npt_category_without_existing_rule(mocker):
    # the category names are resolved from the selection of an existing rule - none exists yet
    testdata = _mock(mocker, rules=[])

    with pytest.raises(AnsibleError, match="Unable to resolve rule category 'Ops'"):
        _run({**PARAMS, 'categories': ['Ops']})

    assert testdata.state == {}


def test_nat_npt_check_mode(mocker):
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'sequence': 200}, check_mode=True)
    assert result['changed']
    assert len(testdata.mutations()) == 0

    result = _run(PARAMS_STATIC, check_mode=True)
    assert result['changed']
    assert len(testdata.mutations()) == 0


def test_nat_npt_delete_and_rerun(mocker):
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'state': 'absent'})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['del', 'apply']
    assert testdata.state == {}

    result = _run({**PARAMS, 'state': 'absent'})
    assert not result['changed']
    assert len(testdata.mutations()) == 2


def test_nat_npt_disable_enable_uses_toggle(mocker):
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'enabled': False})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['toggle', 'apply']
    assert testdata.rule_by_descr('ANSIBLE_TEST_1_1')['enabled'] == '0'

    result = _run({**PARAMS, 'enabled': False})
    assert not result['changed']

    result = _run(PARAMS)
    assert result['changed']
    assert testdata.rule_by_descr('ANSIBLE_TEST_1_1')['enabled'] == '1'


def test_nat_npt_reload_false(mocker):
    testdata = _mock(mocker)
    result = _run({**PARAMS, 'sequence': 200, 'reload': False})
    assert result['changed']
    assert [call[0] for call in testdata.mutations()] == ['set']


def test_nat_npt_list(mocker):
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.nat_npt import Npt

    _mock(mocker, rules=[{
        'enabled': '1', 'log': '1', 'sequence': '100', 'interface': 'wan',
        'source_net': 'fd00:1234::/64', 'destination_net': '', 'trackif': 'opt1',
        'categories': CAT_OPS, 'description': 'ANSIBLE_TEST_1_1',
    }])
    module = MockAnsibleModule()
    module.params.update(PARAMS)
    entries = Npt(module=module, result={'changed': False, 'diff': {'before': {}, 'after': {}}}).get_existing()

    assert len(entries) == 1
    entry = entries[0]
    assert entry['description'] == 'ANSIBLE_TEST_1_1'
    assert entry['enabled'] is True
    assert entry['log'] is True
    assert entry['interface'] == 'wan'
    assert entry['source_net'] == 'fd00:1234::/64'
    assert entry['destination_net'] == ''
    assert entry['track_interface'] == 'opt1'
    assert entry['categories'] == ['Ops']


def test_nat_npt_list_no_rules(mocker):
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.nat_npt import Npt

    _mock(mocker, rules=[])
    module = MockAnsibleModule()
    module.params.update(PARAMS)
    entries = Npt(module=module, result={'changed': False, 'diff': {'before': {}, 'after': {}}}).get_existing()

    assert entries == []
