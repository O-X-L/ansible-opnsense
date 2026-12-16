from copy import deepcopy

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.base_testdata import MockOPNsenseController


class Testdata(MockOPNsenseController):
    """
    Emulates the OPNsense quagga OSPF prefix-list API
    (see: OPNsense/Quagga/Api/OspfsettingsController.php, models/Ospf.xml)
    * 'get' returns the whole model keyed by 'ospf.prefixlists.prefixlist'
    * each entry is identified by its uuid and holds 'name' + 'seqnumber' (+ action/network/enabled)
    """

    def __init__(self, entries: list = None):
        super().__init__()
        self.state = {}
        self.calls = []
        for entry in (entries if entries is not None else []):
            self.state[self._new_uuid()] = self._build_entry(entry)

    def commands(self) -> dict:
        return {
            'get': self._get,
            'addPrefixlist': self._add,
            'setPrefixlist': self._set,
            'delPrefixlist': self._del,
            'togglePrefixlist': self._toggle,
            'reconfigure': self._reconfigure,
        }

    def route_kwargs(self, method) -> list:
        return {
            self._get: [],
            self._add: ['data'],
            self._set: ['uuid', 'data'],
            self._del: ['uuid'],
            self._toggle: ['uuid'],
            self._reconfigure: [],
        }[method]

    @staticmethod
    def _build_entry(entry: dict) -> dict:
        enabled = entry.get('enabled', True)
        if isinstance(enabled, str):
            enabled = enabled == '1'

        return {
            'name': entry['name'],
            'seqnumber': str(entry.get('seqnumber', entry.get('seq', 10))),
            'action': entry.get('action', 'permit'),
            'network': entry.get('network', ''),
            'enabled': '1' if enabled else '0',
        }

    def _get(self) -> dict:
        self.calls.append(('get', None))
        return {'ospf': {'prefixlists': {'prefixlist': deepcopy(self.state)}}}

    def _add(self, data: dict) -> dict:
        entry = data['prefixlist']
        self.calls.append(('add', deepcopy(entry)))
        self.state[self._new_uuid()] = self._build_entry(entry)
        return {'result': 'saved'}

    def _set(self, uuid: str, data: dict) -> dict:
        entry = data['prefixlist']
        self.calls.append(('set', uuid, deepcopy(entry)))
        if uuid not in self.state:
            return self.RES_ERROR

        self.state[uuid] = self._build_entry(entry)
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

    def _reconfigure(self) -> dict:
        self.calls.append(('reconfigure', None))
        return {'status': 'ok'}

    def mutations(self) -> list:
        return [call for call in self.calls if call[0] in ['add', 'set', 'del', 'toggle', 'reconfigure']]

    def entries_by_name(self, name: str) -> list:
        return [entry for entry in self.state.values() if entry['name'] == name]

    def entry_by_name_seq(self, name: str, seq: (int, str)) -> (dict, None):
        for entry in self.state.values():
            if entry['name'] == name and entry['seqnumber'] == str(seq):
                return entry

        return None
