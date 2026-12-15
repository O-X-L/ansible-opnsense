from copy import deepcopy

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.base_testdata import MockOPNsenseController

CATEGORIES = {
    'f8302e34-86fa-4ff2-abcc-7d5b59009f09': 'Ops',
    'f8302e34-86fa-4ff2-abcc-7d5b59009f0a': 'VPN',
}

INTERFACES = {'lan': 'LAN', 'opt1': 'TEST', 'wan': 'WAN'}
TRACK_INTERFACES = {'': 'None', **INTERFACES}

# interface => the interface it tracks ('track6-interface')
TRACKING = {'opt1': 'wan'}

RULE_1 = {
    'enabled': '1', 'log': '0', 'sequence': '100', 'interface': 'wan',
    'source_net': 'fd00:1234::/64', 'destination_net': '', 'trackif': 'opt1',
    'categories': '', 'description': 'ANSIBLE_TEST_1_1',
}


class Testdata_26_7_11(MockOPNsenseController):
    """
    Emulates the OPNsense NPTv6 API (see: OPNsense/Firewall/Api/NptController.php, models/Filter.xml, Filter.php)
    as observed on 26.7.11:
    * 'get' returns the whole filter-model; the npt-rules are a dict keyed by uuid - an empty LIST when none exist
    * option-fields as selection-dicts, booleans as '0'/'1'
    * 'categories' is a ModelRelationField - a selection-dict keyed by the category UUID with the name as value
    * 'trackif' is only valid without an external prefix and if the interface tracks the rule-interface
    """

    def __init__(self, categories: dict = None, rules: list = None, tracking: dict = None):
        super().__init__()
        self.categories = CATEGORIES if categories is None else categories
        self.tracking = TRACKING if tracking is None else tracking
        self.state = {}
        self.calls = []
        for rule in (rules if rules is not None else [RULE_1]):
            self.state[self._new_uuid()] = self._build_entry(rule)

    def commands(self) -> dict:
        return {
            'get': self._get,
            'add_rule': self._add,
            'set_rule': self._set,
            'del_rule': self._del,
            'toggle_rule': self._toggle,
            'apply': self._apply,
        }

    def route_kwargs(self, method) -> list:
        return {
            self._get: [],
            self._add: ['data'],
            self._set: ['uuid', 'data'],
            self._del: ['uuid'],
            self._toggle: ['uuid'],
            self._apply: [],
        }[method]

    @staticmethod
    def _selection(options: dict, selected: (str, list)) -> dict:
        if isinstance(selected, str):
            selected = selected.split(',')

        return {k: {'value': v, 'selected': 1 if k in selected else 0} for k, v in options.items()}

    def _validate(self, rule: dict) -> dict:
        validations = {}
        interface = str(rule.get('interface', ''))
        trackif = str(rule.get('trackif', ''))
        destination_net = str(rule.get('destination_net', ''))

        if interface not in INTERFACES:
            validations['rule.interface'] = 'Option not in list.'

        if str(rule.get('source_net', '')) == '':
            validations['rule.source_net'] = 'A value is required.'

        if trackif == '' and destination_net == '':
            validations['rule.destination_net'] = 'A destination network is required if no track interface is set.'

        if trackif != '':
            if trackif not in INTERFACES:
                validations['rule.trackif'] = 'Option not in list.'

            elif destination_net != '':
                validations['rule.trackif'] = 'A track interface is only allowed without an external prefix.'

            elif trackif != interface and self.tracking.get(trackif) != interface:
                validations['rule.trackif'] = 'This interface is not associated with the current rule interface.'

        for uuid in (str(rule.get('categories', '')).split(',') if str(rule.get('categories', '')) != '' else []):
            if uuid not in self.categories:
                validations['rule.categories'] = 'Option not in list.'

        return validations

    def _build_entry(self, rule: dict) -> dict:
        rule = {k: str(v) for k, v in rule.items()}
        return {
            'enabled': rule.get('enabled', '1'),
            'log': rule.get('log', '0'),
            'sequence': rule.get('sequence', '100'),
            'sort_order': f"400000.{int(rule.get('sequence', '100')):07d}",
            'prio_group': '400000',
            'interface': self._selection(INTERFACES, rule['interface']),
            'source_net': rule['source_net'],
            'destination_net': rule.get('destination_net', ''),
            'trackif': self._selection(TRACK_INTERFACES, rule.get('trackif', '')),
            'categories': self._selection(self.categories, rule.get('categories', '')),
            'description': rule.get('description', ''),
            'audit': {
                'created': {'username': 'root@127.0.0.1', 'time': '1797227761.64', 'description': ''},
                'updated': {'username': 'root@127.0.0.1', 'time': '1797227761.64', 'description': ''},
                'userdata': {'note': ''},
            },
        }

    def _get(self) -> dict:
        self.calls.append(('get', None))
        rules = deepcopy(self.state) if len(self.state) > 0 else []
        return {'filter': {
            'general': {}, 'rules': {'rule': []}, 'snatrules': {'rule': []},
            'npt': {'rule': rules}, 'onetoone': {'rule': []},
        }}

    def _add(self, data: dict) -> dict:
        self.calls.append(('add', deepcopy(data['rule'])))
        validations = self._validate(data['rule'])
        if len(validations) > 0:
            return {'result': 'failed', 'validations': validations}

        uuid = self._new_uuid()
        self.state[uuid] = self._build_entry(data['rule'])
        return {'result': 'saved', 'uuid': uuid}

    def _set(self, uuid: str, data: dict) -> dict:
        self.calls.append(('set', deepcopy(data['rule'])))
        if uuid not in self.state:
            return self.RES_ERROR

        validations = self._validate(data['rule'])
        if len(validations) > 0:
            return {'result': 'failed', 'validations': validations}

        self.state[uuid] = self._build_entry(data['rule'])
        return {'result': 'saved'}

    def _del(self, uuid: str) -> dict:
        self.calls.append(('del', uuid))
        if uuid not in self.state:
            return self.RES_ERROR

        self.state.pop(uuid)
        return {'result': 'deleted'}

    def _toggle(self, uuid: str) -> dict:
        self.calls.append(('toggle', uuid))
        if uuid not in self.state:
            return self.RES_ERROR

        self.state[uuid]['enabled'] = '0' if self.state[uuid]['enabled'] == '1' else '1'
        return {'result': 'ok'}

    def _apply(self) -> dict:
        self.calls.append(('apply', None))
        return {'status': 'ok'}

    def mutations(self) -> list:
        return [call for call in self.calls if call[0] in ['add', 'set', 'del', 'toggle', 'apply']]

    def rule_by_descr(self, descr: str) -> (dict, None):
        for entry in self.state.values():
            if entry['description'] == descr:
                return entry

        return None

    @staticmethod
    def selected(field: dict) -> list:
        return [k for k, v in field.items() if v['selected'] == 1]
