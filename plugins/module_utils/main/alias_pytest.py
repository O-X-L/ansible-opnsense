from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.alias import Alias


def test_alias_url_auth_type_is_select_field():
    assert 'url_auth_type' in Alias.FIELDS_TYPING['select']
