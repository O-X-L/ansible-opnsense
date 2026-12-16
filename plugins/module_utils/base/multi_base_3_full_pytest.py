import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    pytest_mock_http_responses, MockAnsibleModuleWarnException, get_ansible_module_multi_params, ANSIBLE_RESULT, \
    MockOPNsenseModule, AnsibleWarning, AnsibleError
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.util_pytest import log_test
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.base_testdata import GenericTestdata


# create/update/partial-deletion are covered in test_multi_full_create
# purge delete/disable are covered in test_multi_full_purge


BASE_PARAMS = dict(
    p1=dict(type='str', required=True),
    p2=dict(type='str'),
    p3=dict(type='str'),
    state=dict(type='str'),
    enabled=dict(type='bool'),
    debug=dict(type='bool'),
    reload=dict(type='bool'),
    profiling=dict(type='bool'),
    match_fields=dict(type='list', elements='str'),
)
PARAM_DEFAULTS = {
    'reload': False, 'debug': False, 'profiling': False, 'match_fields': ['p1'],
}
PARAM_ENTRY_DEFAULTS = {
    'enabled': True, 'state': 'present', 'profiling': False, 'debug': False, 'p2': '', 'p3': '',
}

class MockOPNsenseModuleMulti(MockOPNsenseModule):
    FIELD_ID = 'p1'
    FIELDS_CHANGE = ['p2', 'p3', 'enabled']
    FIELDS_TYPING = {
        'bool': ['enabled'],
    }
    FIELDS_ALL = [FIELD_ID]
    FIELDS_ALL.extend(FIELDS_CHANGE)


def test_multi_module_base(mocker):
    pytest_mock_http_responses(
        mocker=mocker,
        handler=GenericTestdata(),
    )

    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import build_multi_mod_args, \
        MultiModule

    am = MockAnsibleModuleWarnException()
    am.params = get_ansible_module_multi_params()
    am.params = {**PARAM_DEFAULTS, **am.params}

    res = ANSIBLE_RESULT
    mm = MultiModule(
        module=am,
        result=res,
        entry_args=BASE_PARAMS,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )

    with pytest.raises(AnsibleError):
        # invalid multi-module parameters
        mm.process()

    # basic multi-entries
    mm.p['multi'] = [{'p1': 'a'}]
    mm._init_cases()
    mm.process()
    assert mm._is_multi_crud()
    assert not mm._is_multi_purge()
    mm.p['multi'] = []

    # assert not res['changed']
    # assert len(res['diff']['before']) == 0
    # assert len(res['diff']['after']) == 0

    # purge multi-entries
    mm.p['multi_purge'] = [{'p1': 'a'}]
    mm._init_cases()
    mm.process()
    assert not mm._is_multi_crud()
    assert mm._is_multi_purge()
    mm.p['multi_purge'] = []

    # purge filter on all
    mm.p['multi_control']['purge_filter'] = {'name': 'abc'}
    mm._init_cases()
    assert not mm._is_multi_crud()
    assert mm._is_multi_purge()
    mm.process()

    # purge filter with specific-list
    mm.p['multi_purge'] = [{'p1': 'a'}]
    assert not mm._is_multi_crud()
    assert mm._is_multi_purge()
    mm._init_cases()
    mm.process()
    mm.p['multi_purge'] = []

    mm.p['multi_control']['purge_filter'] = {}

    # purge unconfigured/orphaned
    mm.p['multi'] = [{'p1': 'a'}]
    mm.p['multi_control']['purge_orphaned'] = True
    mm._init_cases()
    mm.process()
    assert mm._is_multi_crud()
    assert not mm._is_multi_purge()
    mm.p['multi'] = []
    mm.p['multi_control']['purge_orphaned'] = False


@pytest.mark.parametrize('mc, entry_args, raises', [
    (
        {},
        BASE_PARAMS,
        None,
    ),
    (
        {},
        {**BASE_PARAMS, 'p2': {'type': 'int', 'required': True}},
        AnsibleWarning,
    ),
    (
        {'fail_verify': True},
        {**BASE_PARAMS, 'p2': {'type': 'int', 'required': True}},
        AnsibleError,
    ),
])
def test_multi_full_create_minimal(mocker, mc, entry_args, raises):
    log_test('multi-full-create-minimal')

    pytest_mock_http_responses(
        mocker=mocker,
        handler=GenericTestdata(),
    )

    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import build_multi_mod_args, \
        MultiModule

    am = MockAnsibleModuleWarnException()
    am.params = get_ansible_module_multi_params()

    am.params['multi'] = [
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test1', 'p2': 'a'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test2'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test3', 'state': 'absent'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test4', 'state': 'present'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test5', 'enabled': True},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test6', 'enabled': False},
    ]
    am.params['multi_control'] = {**am.params['multi_control'], **mc}
    am.params = {**PARAM_DEFAULTS, **am.params}

    mm = MultiModule(
        module=am,
        result=ANSIBLE_RESULT,
        entry_args=entry_args,
        kind='test',
        obj=MockOPNsenseModuleMulti,
        validation=True,
    )

    assert mm._has_multi_crud_entries
    assert not mm._has_multi_purge_entries
    assert not mm._has_multi_purge_filters

    assert not mm._is_multi_purge()
    assert mm._is_multi_crud()

    if raises is not None:
        with pytest.raises(raises):
            mm.process()

    else:
        mm.process()


@pytest.mark.parametrize('mc, entry_args', [
    (
        {},
        BASE_PARAMS,
    ),
])
def test_multi_full_create(mocker, mc, entry_args):
    log_test('multi-full-create')

    testdata = GenericTestdata()
    pytest_mock_http_responses(
        mocker=mocker,
        handler=testdata,
    )

    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import build_multi_mod_args, \
        MultiModule

    ### CREATE ###
    am = MockAnsibleModuleWarnException()
    am.params = get_ansible_module_multi_params()
    am.params['multi'] = [
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test1', 'p2': 'a'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test2'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test3', 'state': 'absent'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test4', 'state': 'present'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test5', 'enabled': True},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test6', 'enabled': False},
    ]
    am.params['multi_control'] = {**am.params['multi_control'], **mc}
    am.params = {**PARAM_DEFAULTS, **am.params}

    mm = MultiModule(
        module=am,
        result=ANSIBLE_RESULT,
        entry_args=entry_args,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )

    assert mm._has_multi_crud_entries
    assert not mm._has_multi_purge_entries
    assert not mm._has_multi_purge_filters

    assert not mm._is_multi_purge()
    assert mm._is_multi_crud()

    mm.process()

    # [{'p1': 'test1', 'p2': 'a', 'p3': '', 'enabled': 1},
    #  {'p1': 'test2', 'p2': '', 'p3': '', 'enabled': 1},
    #  {'p1': 'test4', 'p2': '', 'p3': '', 'enabled': 1},
    #  {'p1': 'test5', 'p2': '', 'p3': '', 'enabled': 1},
    #  {'p1': 'test6', 'p2': '', 'p3': '', 'enabled': 0}]
    entries = list(testdata.state.values())

    assert len(entries) == 5
    for entry in entries:
        assert entry['p3'] == ''
        assert entry['p1'] != 'test3'  # absent

        if entry['p1'] == 'test1':
            assert entry['p2'] == 'a'

        else:
            assert entry['p2'] == ''

        if entry['p1'] != 'test6':
            assert entry['enabled'] == 1

        else:
            assert entry['enabled'] == 0

    ### PARTIAL UPDATE ###
    am.params = get_ansible_module_multi_params()
    am.params['multi'] = [
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test1', 'p2': 'b'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test3', 'state': 'absent'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test4', 'state': 'absent'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test5', 'enabled': False},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test6', 'enabled': True},
    ]
    am.params['multi_control'] = {**am.params['multi_control'], **mc}
    am.params = {**PARAM_DEFAULTS, **am.params}

    mm = MultiModule(
        module=am,
        result=ANSIBLE_RESULT,
        entry_args=entry_args,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    # [{'p1': 'test1', 'p2': 'b', 'p3': '', 'enabled': 1},
    #  {'p1': 'test2', 'p2': '', 'p3': '', 'enabled': 1},
    #  {'p1': 'test5', 'p2': '', 'p3': '', 'enabled': 0},
    #  {'p1': 'test6', 'p2': '', 'p3': '', 'enabled': 1}]
    entries = list(testdata.state.values())

    assert len(entries) == 4
    assert 'test2' in [e['p1'] for e in entries]  # we did not manage this entry; it should not be touched
    def check2(_entries):
        for e in _entries:
            assert e['p3'] == ''
            assert e['p1'] != 'test3'  # absent
            assert e['p1'] != 'test4'  # absent

            if e['p1'] == 'test1':
                assert e['p2'] == 'b'

            else:
                assert e['p2'] == ''

            if e['p1'] != 'test5':
                assert e['enabled'] == 1

            else:
                assert e['enabled'] == 0

    check2(entries)

    ### PURGE UNCONFIGURED ###
    am.params['multi_control']['purge_unconfigured'] = True

    mm = MultiModule(
        module=am,
        result=ANSIBLE_RESULT,
        entry_args=entry_args,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    # [{'p1': 'test1', 'p2': 'b', 'p3': '', 'enabled': 1},
    #  {'p1': 'test5', 'p2': '', 'p3': '', 'enabled': 0},
    #  {'p1': 'test6', 'p2': '', 'p3': '', 'enabled': 1}]
    entries = list(testdata.state.values())

    assert len(entries) == 3
    assert 'test2' not in [e['p1'] for e in entries]
    check2(entries)

    ### PURGE ALL - with configured entries (must be kept) ###
    am.params['multi_control']['purge_unconfigured'] = False
    am.params['multi_control']['purge_all'] = True

    mm = MultiModule(
        module=am,
        result=ANSIBLE_RESULT,
        entry_args=entry_args,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    # configured entries must not be purged
    entries = list(testdata.state.values())
    assert len(entries) == 3
    check2(entries)

    ### PURGE ALL - without configured entries (must purge everything) ###
    am.params['multi'] = []

    mm = MultiModule(
        module=am,
        result=ANSIBLE_RESULT,
        entry_args=entry_args,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    assert len(testdata.state) == 0


def test_multi_full_purge(mocker):
    log_test('multi-full-purge')

    testdata = GenericTestdata()
    pytest_mock_http_responses(
        mocker=mocker,
        handler=testdata,
    )

    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import build_multi_mod_args, \
        MultiModule

    ### CREATE ###
    am = MockAnsibleModuleWarnException()
    am.params = get_ansible_module_multi_params()
    am.params['multi'] = [
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test1', 'p2': 'a'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test2', 'p2': 'b'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test3', 'p2': 'c'},
    ]
    am.params = {**PARAM_DEFAULTS, **am.params}

    mm = MultiModule(
        module=am,
        result=ANSIBLE_RESULT,
        entry_args=BASE_PARAMS,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    assert len(testdata.state) == 3

    ### PURGE DELETE via multi_purge-entries ###
    am.params = get_ansible_module_multi_params()
    am.params['multi_purge'] = [
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test1'},
    ]
    am.params = {**PARAM_DEFAULTS, **am.params}

    res = dict(changed=False, diff={'before': {}, 'after': {}})
    mm = MultiModule(
        module=am,
        result=res,
        entry_args=BASE_PARAMS,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    assert res['changed']
    assert len(testdata.state) == 2
    assert 'test1' not in [e['p1'] for e in testdata.state.values()]

    ### PURGE DISABLE via multi_purge-entries ###
    am.params = get_ansible_module_multi_params()
    am.params['multi_purge'] = [
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'test2'},
    ]
    am.params['multi_control'] = {**am.params['multi_control'], 'purge_action': 'disable'}
    am.params = {**PARAM_DEFAULTS, **am.params}

    res = dict(changed=False, diff={'before': {}, 'after': {}})
    mm = MultiModule(
        module=am,
        result=res,
        entry_args=BASE_PARAMS,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    assert res['changed']
    assert len(testdata.state) == 2
    for e in testdata.state.values():
        if e['p1'] == 'test2':
            assert str(e['enabled']) == '0'

        else:
            assert str(e['enabled']) == '1'

    ### PURGE DELETE via purge_filter ###
    am.params = get_ansible_module_multi_params()
    am.params['multi_control'] = {**am.params['multi_control'], 'purge_filter': {'p2': 'c'}}
    am.params = {**PARAM_DEFAULTS, **am.params}

    res = dict(changed=False, diff={'before': {}, 'after': {}})
    mm = MultiModule(
        module=am,
        result=res,
        entry_args=BASE_PARAMS,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    assert res['changed']
    assert len(testdata.state) == 1
    assert 'test3' not in [e['p1'] for e in testdata.state.values()]
    assert 'test2' in [e['p1'] for e in testdata.state.values()]  # disabled, but still present


def test_multi_full_purge_all_with_new_entry(mocker):
    log_test('multi-full-purge-all-with-new-entry')

    testdata = GenericTestdata()
    pytest_mock_http_responses(
        mocker=mocker,
        handler=testdata,
    )

    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import build_multi_mod_args, \
        MultiModule

    ### CREATE existing entries ###
    am = MockAnsibleModuleWarnException()
    am.params = get_ansible_module_multi_params()
    am.params['multi'] = [
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'existing1', 'p2': 'a'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'existing2', 'p2': 'b'},
    ]
    am.params = {**PARAM_DEFAULTS, **am.params}

    mm = MultiModule(
        module=am,
        result=ANSIBLE_RESULT,
        entry_args=BASE_PARAMS,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    assert len(testdata.state) == 2

    ### PURGE ALL + brand-new entry in the same run ###
    am.params = get_ansible_module_multi_params()
    am.params['multi'] = [
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'existing1', 'p2': 'a'},
        {**PARAM_ENTRY_DEFAULTS, 'p1': 'newentry', 'p2': 'c'},
    ]
    am.params['multi_control'] = {**am.params['multi_control'], 'purge_all': True}
    am.params = {**PARAM_DEFAULTS, **am.params}

    res = dict(changed=False, diff={'before': {}, 'after': {}})
    mm = MultiModule(
        module=am,
        result=res,
        entry_args=BASE_PARAMS,
        kind='test',
        obj=MockOPNsenseModuleMulti,
    )
    mm.process()

    # the new entry must have been created, the configured one kept, the unconfigured one purged
    names = [e['p1'] for e in testdata.state.values()]
    assert res['changed']
    assert len(testdata.state) == 2
    assert 'newentry' in names
    assert 'existing1' in names
    assert 'existing2' not in names
