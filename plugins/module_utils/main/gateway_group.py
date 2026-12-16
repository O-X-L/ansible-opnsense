from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.api import \
    Session
from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import BaseModule


class GatewayGroup(BaseModule):
    FIELD_ID = 'name'
    CMDS = {
        'add': 'add',
        'del': 'del',
        'set': 'set',
        'search': 'search',
        'detail': 'get',
    }
    API_KEY_PATH = 'gateway_group'
    API_MOD = 'routing'
    API_CONT = 'group_settings'
    FIELDS_CHANGE = ['description', 'trigger', 'pool_opts', 'tier1', 'tier2', 'tier3', 'tier4', 'tier5']
    FIELDS_ALL = ['name']
    FIELDS_ALL.extend(FIELDS_CHANGE)
    FIELDS_TRANSLATE = {
        'description': 'descr',
        'pool_opts': 'poolopts',
        'tier1': 'item',
        'tier2': 'item2',
        'tier3': 'item3',
        'tier4': 'item4',
        'tier5': 'item5',
    }
    FIELDS_TYPING = {
        'list': ['tier1', 'tier2', 'tier3', 'tier4', 'tier5'],
        'select': ['trigger', 'pool_opts'],
    }
    EXIST_ATTR = 'gateway_group'
    STR_VALIDATIONS = {
        'name': r'^[a-zA-Z0-9_\-]{1,32}$',
    }

    def __init__(self, module: AnsibleModule, result: dict, session: Session = None, fail: dict = None):
        BaseModule.__init__(self=self, m=module, r=result, s=session, f=fail)
        self.gateway_group = {}
