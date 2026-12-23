from copy import deepcopy

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.testdata.base_testdata import \
    MockOPNsenseController


def entry(name: str, content: list, type_: str = 'host') -> dict:
    """Builds a raw OPNsense alias entry as returned by the API."""
    return {
        'name': name,
        'type': {type_: {'value': type_.capitalize(), 'selected': 1}},
        'enabled': '1',
        'content': {c: {'value': c, 'selected': 1} for c in content},
        'description': '',
        'counters': '0',
        'categories': '',
        'updatefreq': '',
        'interface': '',
        'path_expression': '',
        'expire': '',
        'authtype': '',
        'username': '',
        'password': '',
    }


class AliasTestdata(MockOPNsenseController):
    """
    Emulates the OPNsense firewall alias API (see: OPNsense/Firewall/Api/AliasController.php).
    * 'get' returns the whole alias model.
    * 'set_item' only changes the provided fields.
    * 'del_item' refuses to delete aliases that are still referenced by another alias.
    """

    def __init__(self, entries: list = None):
        super().__init__()
        self.state = {}
        self.calls = []
        for e in entries or []:
            self.state[self._new_uuid()] = e

    def commands(self) -> dict:
        return {
            'get': self._get,
            'set_item': self._set,
            'del_item': self._del,
        }

    def route_kwargs(self, method) -> list:
        return {
            self._get: [],
            self._set: ['uuid', 'data'],
            self._del: ['uuid'],
        }[method]

    def _get(self) -> dict:
        self.calls.append(('get', None))
        return {'alias': {'aliases': {'alias': deepcopy(self.state)}}}

    def _set(self, uuid: str, data: dict) -> dict:
        if uuid not in self.state:
            return {'result': 'failed'}

        alias = deepcopy(data['alias'])
        self.calls.append(('set', alias['name']))
        for field in ['type', 'authtype']:
            alias[field] = {alias[field]: {'value': alias[field], 'selected': 1}}

        alias['content'] = {c: {'value': c, 'selected': 1} for c in alias['content'].split('\n')}
        self.state[uuid].update(alias)
        return {'result': 'saved'}

    def _del(self, uuid: str) -> dict:
        if uuid not in self.state:
            return {'result': 'failed'}

        name = self.state[uuid]['name']
        self.calls.append(('del', name))
        if self._referenced(name, uuid):
            return {'result': 'failed', 'validations': {'alias': 'Cannot delete alias. Currently in use'}}

        self.state.pop(uuid)
        return {'result': 'deleted'}

    def _referenced(self, name: str, uuid: str) -> bool:
        for other_uuid, other in self.state.items():
            if other_uuid != uuid and name in other['content']:
                return True

        return False

    def names(self) -> list:
        return [e['name'] for e in self.state.values()]

    def mutations(self) -> list:
        return [call for call in self.calls if call[0] in ['set', 'del']]
