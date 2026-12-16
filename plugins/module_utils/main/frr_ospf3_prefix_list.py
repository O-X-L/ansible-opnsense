from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.api import \
    Session
from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.validate import \
    is_unset
from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.module import BaseModule


class Prefix(BaseModule):
    DEFAULT_SEQ = 10
    CMDS = {
        'add': 'addPrefixlist',
        'del': 'delPrefixlist',
        'set': 'setPrefixlist',
        'search': 'get',
        'toggle': 'togglePrefixlist',
    }
    API_KEY_PATH = 'ospf6.prefixlists.prefixlist'
    API_MOD = 'quagga'
    API_CONT = 'ospf6settings'
    API_CONT_REL = 'service'
    FIELDS_CHANGE = ['action', 'network']
    FIELDS_MATCH = ['seq', 'name']
    FIELDS_ALL = ['enabled']
    FIELDS_ALL.extend(FIELDS_MATCH)
    FIELDS_ALL.extend(FIELDS_CHANGE)
    INT_VALIDATIONS = {
        'seq': {'min': 10, 'max': 99},
    }
    FIELDS_TRANSLATE = {
        'seq': 'seqnumber',
    }
    FIELDS_TYPING = {
        'bool': ['enabled'],
        'select': ['action'],
    }
    EXIST_ATTR = 'prefix'

    def __init__(self, module: AnsibleModule, result: dict, session: Session = None, fail: dict = None):
        BaseModule.__init__(self=self, m=module, r=result, s=session, f=fail)
        self.prefix = {}

    def check(self) -> None:
        if self.p['state'] == 'present':
            if is_unset(self.p['seq']):
                self.p['seq'] = self.DEFAULT_SEQ

            if is_unset(self.p['action']) or is_unset(self.p['network']):
                self.m.fail_json(
                    'To create a OSPF prefix-list you need to provide its action and network!'
                )

        match_fields = self.FIELDS_MATCH
        if self.p.get('state') == 'absent' and is_unset(self.p['seq']):
            match_fields = ['name']

        self._base_check(match_fields=match_fields)
