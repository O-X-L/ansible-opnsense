import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import GeneralModule
from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.dnsmasq_general import General


@pytest.mark.parametrize('add_subnet, strip_subnet', [(True, False), (False, True)])
def test_request_has_both_subnet_options(mocker, add_subnet, strip_subnet):
    mocker.patch.object(GeneralModule, '__init__', return_value=None)
    general = General(module=None, result={})
    general.p = {field: '' for field in General.FIELDS_ALL}
    general.p.update({'add_subnet': add_subnet, 'strip_subnet': strip_subnet})
    general.e = {}
    general.settings = {}

    request = general._base_build_request()[General.API_KEY_PATH]

    assert request['add_subnet'] == int(add_subnet)
    assert request['strip_subnet'] == int(strip_subnet)
