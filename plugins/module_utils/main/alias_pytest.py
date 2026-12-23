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


URL_ALIAS = {
    'name': 'ANSIBLE_TEST_URL', 'content': ['https://test.oxlorg.net/list.txt'], 'updatefreq_days': '2',
    'url_auth_type': 'Basic', 'url_username': 'test', 'url_password': '0123', 'state': 'present', 'reload': False,
}


def _run_single(params: dict) -> dict:
    # pylint: disable=C0415
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.alias import ALIAS_MOD_ARGS

    module = MockAnsibleModule()
    module.params.update({k: v.get('default') for k, v in ALIAS_MOD_ARGS.items()})
    module.params.update(params)
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    module_wrapper(Alias(module=module, result=result))
    return result


def _mock_url_alias(mocker, type_: str) -> AliasTestdata:
    return _mock(mocker, entries=[{
        **alias_entry('ANSIBLE_TEST_URL', ['https://test.oxlorg.net/list.txt'], type_),
        'updatefreq': '2',
        'authtype': {'': {'value': 'None', 'selected': 0}, 'Basic': {'value': 'Basic', 'selected': 1}},
        'username': 'test',
        'password': '0123',
    }])


@pytest.mark.parametrize('type_', ['urltable', 'urljson'])
@pytest.mark.parametrize('change', [{'url_auth_type': 'Bearer'}, {'url_username': 'new'}, {'url_password': '123'}])
def test_alias_url_auth_changed(mocker, type_, change):
    testdata = _mock_url_alias(mocker, type_)
    params = {**URL_ALIAS, 'type': type_, **change}

    assert _run_single(params)['changed']
    assert testdata.mutations() == [('set', 'ANSIBLE_TEST_URL')]

    # the changed value has to be saved
    assert not _run_single(params)['changed']


@pytest.mark.parametrize('type_', ['urltable', 'urljson'])
def test_alias_url_auth_unchanged(mocker, type_):
    testdata = _mock_url_alias(mocker, type_)

    assert not _run_single({**URL_ALIAS, 'type': type_})['changed']
    assert testdata.mutations() == []
