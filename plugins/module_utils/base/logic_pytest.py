from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.logic import BaseLogic
from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    MockAnsibleModule


class DummySearchLogic(BaseLogic):
    CMDS = {
        'search': 'search_rule',
        'detail': 'get_rule',
    }
    API_KEY_PATH = 'rule'
    API_MOD = 'firewall'
    API_CONT = 'source_nat'
    FIELDS_ALL = []
    FIELDS_CHANGE = []
    FIELDS_TYPING = {}

    def check(self) -> None:
        return


def test_search_skips_detail_lookup_for_automatic_entries(mocker):
    module = MockAnsibleModule()
    module.params.update({
        'description': 'automatic_isakmp_wan',
    })
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    logic = DummySearchLogic(module, result)
    setattr(logic, BaseLogic.ATTR_SKIP_AUTO_ENTRIES, True)

    automatic_entry = {
        'uuid': 'auto-rule-1',
        'description': 'automatic_isakmp_wan',
        'is_automatic': True,
    }

    mocker.patch.object(logic, 'api_search_post', return_value=[automatic_entry])
    mocker.patch.object(logic, '_api_get')

    entries = logic.search(match_fields=['description'])

    assert entries == []


def _find_single_link_logic(interface: str) -> DummySearchLogic:
    module = MockAnsibleModule()
    module.params.update({'interface': interface})
    result = {'changed': False, 'diff': {'before': {}, 'after': {}}}
    return DummySearchLogic(module, result)


def test_find_single_link_accepts_select_key():
    logic = _find_single_link_logic('lan')
    existing = {
        'lan': {'value': 'LAN', 'selected': 1},
        'opt1': {'value': 'LAN2', 'selected': 0},
    }

    logic.find_single_link(field='interface', existing=existing, existing_field_id='value')

    assert logic.p['interface'] == 'lan'


def test_find_single_link_accepts_display_name():
    logic = _find_single_link_logic('LAN')
    existing = {
        'lan': {'value': 'LAN', 'selected': 1},
        'opt1': {'value': 'LAN2', 'selected': 0},
    }

    logic.find_single_link(field='interface', existing=existing, existing_field_id='value')

    assert logic.p['interface'] == 'lan'
