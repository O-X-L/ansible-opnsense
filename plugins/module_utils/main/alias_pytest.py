import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.alias import Alias
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    pytest_mock_http_responses, MockAnsibleModule, AnsibleError, get_ansible_module_multi_params
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.alias_testdata import \
    AliasTestdata, entry as alias_entry


def test_alias_url_auth_type_is_select_field():
    assert 'url_auth_type' in Alias.FIELDS_TYPING['select']


def _mock(mocker, entries: list) -> AliasTestdata:
    testdata = AliasTestdata(entries=entries)
    pytest_mock_http_responses(mocker=mocker, handler=testdata)
    return testdata


def _run_multi(params_control: dict, multi: list = None, multi_purge: list = None) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_multi_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.multi import build_multi_mod_args
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.alias import ALIAS_MOD_ARGS
    from ansible_collections.oxlorg.opnsense.plugins.modules.alias_multi import MultiCallbacks

    entry_multi_args = build_multi_mod_args(
        mod_args=ALIAS_MOD_ARGS,
        aliases=['aliases'],
        not_required=['name'],
    )

    module = MockAnsibleModule()
    module.params = get_ansible_module_multi_params()
    module.params['multi'] = multi or []
    module.params['multi_purge'] = multi_purge or []
    module.params['multi_control'] = {**module.params['multi_control'], **params_control}
    module.params['match_fields'] = ['name']
    module.params['reload'] = False

    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}

    module_multi_wrapper(
        module=module,
        result=result,
        obj=Alias,
        kind='alias',
        entry_args=entry_multi_args,
        callbacks=MultiCallbacks(),
    )
    return result


def test_alias_purge_all_skips_referenced_alias(mocker):
    testdata = _mock(mocker, entries=[
        alias_entry('ANSIBLE_TEST_4_3', ['80', '443'], 'port'),
        alias_entry('ANSIBLE_TEST_4_1', ['192.168.1.1', '192.168.1.2']),
        alias_entry('ANSIBLE_TEST_4_2', ['ANSIBLE_TEST_4_1']),
    ])

    result = _run_multi({'purge_all': True})

    assert result['changed']
    assert testdata.names() == ['ANSIBLE_TEST_4_1']
    assert sorted(name for _, name in testdata.mutations()) == [
        'ANSIBLE_TEST_4_1', 'ANSIBLE_TEST_4_2', 'ANSIBLE_TEST_4_3',
    ]


def test_alias_purge_referenced_alias_fails(mocker):
    testdata = _mock(mocker, entries=[
        alias_entry('ANSIBLE_TEST_4_1', ['192.168.1.1', '192.168.1.2']),
        alias_entry('ANSIBLE_TEST_4_2', ['ANSIBLE_TEST_4_1']),
    ])

    with pytest.raises(AnsibleError, match='Currently in use'):
        _run_multi({'fail_process': True}, multi_purge=[{'name': 'ANSIBLE_TEST_4_1'}])

    assert testdata.names() == ['ANSIBLE_TEST_4_1', 'ANSIBLE_TEST_4_2']
