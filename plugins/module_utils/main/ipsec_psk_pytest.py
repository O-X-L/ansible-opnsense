from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import BaseModule
from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.ipsec_psk import PreSharedKey


def test_ipsec_psk_supports_description():
    assert 'description' in PreSharedKey.FIELDS_CHANGE
    assert PreSharedKey.FIELDS_TRANSLATE['description'] == 'description'


def test_ipsec_psk_keeps_existing_description_when_unset(mocker):
    mocker.patch.object(BaseModule, '__init__', return_value=None)
    psk = PreSharedKey(module=None, result={}, session=None, fail=None)
    psk.m = mocker.Mock()
    psk.p = {'state': 'present', 'psk': 'secret', 'description': ''}
    psk.r = {'diff': {'before': {}, 'after': {}}}
    psk.exists = True
    psk.psk = {'description': 'existing description'}

    mocker.patch.object(psk, '_base_check')
    mocker.patch.object(
        psk,
        'build_diff',
        side_effect=lambda data: {'description': data['description']},
    )

    psk.check()

    assert psk.p['description'] == 'existing description'
    assert psk.r['diff']['after'] == {'description': 'existing description'}


def test_ipsec_psk_does_not_override_provided_description(mocker):
    mocker.patch.object(BaseModule, '__init__', return_value=None)
    psk = PreSharedKey(module=None, result={}, session=None, fail=None)
    psk.m = mocker.Mock()
    psk.p = {'state': 'present', 'psk': 'secret', 'description': 'provided description'}
    psk.r = {'diff': {'before': {}, 'after': {}}}
    psk.exists = True
    psk.psk = {'description': 'existing description'}

    mocker.patch.object(psk, '_base_check')
    build_diff = mocker.patch.object(psk, 'build_diff')

    psk.check()

    assert psk.p['description'] == 'provided description'
    build_diff.assert_not_called()
