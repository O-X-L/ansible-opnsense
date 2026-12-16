from copy import deepcopy

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.base_testdata import MockOPNsenseController

GATEWAYS = {'WAN_GW': 'WAN_GW', 'WAN2_GW': 'WAN2_GW', 'LAN_GW': 'LAN_GW'}

TRIGGER_OPTIONS = {
    'down': 'Member Down',
    'downloss': 'Packet Loss',
    'downlatency': 'High Latency',
    'downlosslatency': 'Packet Loss and High Latency',
}

POOL_OPTIONS = {
    '': 'Default',
    'round-robin': 'Round Robin',
    'round-robin sticky-address': 'Round Robin with Sticky Address',
}

GROUP_1 = {
    'name': 'ANSIBLE_TEST_1_1',
    'item': 'WAN_GW,WAN2_GW',
    'item2': '',
    'item3': '',
    'item4': '',
    'item5': '',
    'trigger': 'down',
    'poolopts': '',
    'descr': '',
}


class Testdata_26_7_11(MockOPNsenseController):
    """
    Emulates the OPNsense gateway-group API (see: OPNsense/Routing/Api/GroupSettingsController.php,
    models/OPNsense/Routing/GatewayGroups.xml) as observed on 26.7.11:
    * 'search' returns minimal rows (uuid + name)
    * 'get' returns the full 'gateway_group' node with option-fields as selection-dicts
    * the tiers 'item'..'item5' are multi-select fields keyed by the gateway name
    """

    def __init__(self, groups: list = None):
        super().__init__()
        self.state = {}
        self.calls = []
        for group in (groups if groups is not None else [GROUP_1]):
            self.state[self._new_uuid()] = self._build_entry(group)

    def commands(self) -> dict:
        return {
            'search': self._search,
            'get': self._detail,
            'add': self._add,
            'set': self._set,
            'del': self._del,
            'reconfigure': self._reconfigure,
        }

    def route_kwargs(self, method) -> list:
        return {
            self._search: ['data'],
            self._detail: ['params'],
            self._add: ['data'],
            self._set: ['uuid', 'data'],
            self._del: ['uuid'],
            self._reconfigure: [],
        }[method]

    @staticmethod
    def _selection(options: dict, selected) -> dict:
        if isinstance(selected, str):
            selected = selected.split(',')

        return {k: {'value': v, 'selected': 1 if k in selected else 0} for k, v in options.items()}

    def _build_entry(self, group: dict) -> dict:
        return {
            'name': group['name'],
            'item': self._selection(GATEWAYS, group.get('item', '')),
            'item2': self._selection(GATEWAYS, group.get('item2', '')),
            'item3': self._selection(GATEWAYS, group.get('item3', '')),
            'item4': self._selection(GATEWAYS, group.get('item4', '')),
            'item5': self._selection(GATEWAYS, group.get('item5', '')),
            'trigger': self._selection(TRIGGER_OPTIONS, group.get('trigger', 'down')),
            'poolopts': self._selection(POOL_OPTIONS, group.get('poolopts', '')),
            'descr': group.get('descr', ''),
        }

    @staticmethod
    def _selected_key(field: dict) -> str:
        return next((k for k, v in field.items() if v['selected'] == 1), '')

    def _raw_entry(self, uuid: str) -> dict:
        entry = self.state[uuid]
        return {
            'uuid': uuid,
            'name': entry['name'],
            'item': ','.join(self.selected(entry['item'])),
            'item2': ','.join(self.selected(entry['item2'])),
            'item3': ','.join(self.selected(entry['item3'])),
            'item4': ','.join(self.selected(entry['item4'])),
            'item5': ','.join(self.selected(entry['item5'])),
            'trigger': self._selected_key(entry['trigger']),
            'poolopts': self._selected_key(entry['poolopts']),
            'descr': entry['descr'],
        }

    def _search(self, data: dict = None) -> dict:
        del data
        self.calls.append(('search', None))
        rows = [self._raw_entry(uuid) for uuid in self.state]
        return {'rows': rows, 'rowCount': len(rows), 'total': len(rows), 'current': 1}

    def _detail(self, params: list, data: dict = None) -> dict:
        del data
        uuid = params[0] if len(params) > 0 else None
        self.calls.append(('get', uuid))
        if uuid is None or uuid not in self.state:
            # the API returns a blank node when no uuid is requested
            return {'gateway_group': self._build_entry({'name': ''})}

        return {'gateway_group': deepcopy(self.state[uuid])}

    def _add(self, data: dict) -> dict:
        group = data['gateway_group']
        self.calls.append(('add', deepcopy(group)))
        uuid = self._new_uuid()
        self.state[uuid] = self._build_entry(group)
        return {'result': 'saved', 'uuid': uuid}

    def _set(self, uuid: str, data: dict) -> dict:
        group = data['gateway_group']
        self.calls.append(('set', deepcopy(group)))
        if uuid not in self.state:
            return {'result': 'failed'}

        self.state[uuid] = self._build_entry(group)
        return {'result': 'saved'}

    def _del(self, uuid: str) -> dict:
        self.calls.append(('del', uuid))
        if uuid not in self.state:
            return {'result': 'failed'}

        self.state.pop(uuid)
        return {'result': 'deleted'}

    def _reconfigure(self) -> dict:
        self.calls.append(('reconfigure', None))
        return {'status': 'ok'}

    def mutations(self) -> list:
        return [call for call in self.calls if call[0] in ['add', 'set', 'del', 'reconfigure']]

    def group_by_name(self, name: str) -> (dict, None):
        for entry in self.state.values():
            if entry['name'] == name:
                return entry

        return None

    @staticmethod
    def selected(field: dict) -> list:
        return [k for k, v in field.items() if v['selected'] == 1]
