from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.unbound_host import Host


def test_unbound_host_add_ptr_is_bool_field():
    assert 'add_ptr' in Host.FIELDS_TYPING['bool']


def test_unbound_host_add_ptr_is_change_field():
    assert 'add_ptr' in Host.FIELDS_CHANGE


def test_unbound_host_add_ptr_is_translated():
    assert Host.FIELDS_TRANSLATE['add_ptr'] == 'addptr'
