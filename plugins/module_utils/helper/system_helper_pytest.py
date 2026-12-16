import pytest

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.mock_pytest import \
    AnsibleError


def test_placeholder():
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system import \
        _opn_reachable_ipv, _opn_reachable, _wait_msg, wait_for_response, get_upgrade_status, \
        wait_for_update


class MockSystemModule:
    def __init__(self, wait_timeout: int = 90, action: str = 'update', poll_interval: int = 2):
        self.params = {
            'wait_timeout': wait_timeout,
            'action': action,
            'poll_interval': poll_interval,
        }

    def warn(self, msg: str):
        pass

    def fail_json(self, msg: str):
        raise AnsibleError(msg)


def test_wait_for_update_recovers_after_connection_error(mocker):
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system import \
        wait_for_update
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.api import \
        ApiResponseError

    mocker.patch('ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system.sleep')
    mock_get_status = mocker.patch(
        'ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system.get_upgrade_status',
        side_effect=[
            ConnectionError('unreachable'),
            ApiResponseError(status_code=404, msg='404 Not Found'),
            {'status': 'done', 'log': 'ok'},
        ],
    )

    module = MockSystemModule(wait_timeout=30, action='update', poll_interval=0)
    assert wait_for_update(module=module, s=object()) is True
    assert mock_get_status.call_count == 3


def test_wait_for_update_fails_on_genuine_api_error(mocker):
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system import \
        wait_for_update
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.api import \
        ApiResponseError

    mocker.patch('ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system.sleep')
    mocker.patch(
        'ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system.get_upgrade_status',
        side_effect=ApiResponseError(status_code=500, msg='boom'),
    )

    module = MockSystemModule(wait_timeout=30, action='update', poll_interval=0)
    with pytest.raises(AnsibleError):
        wait_for_update(module=module, s=object())


def test_wait_for_update_returns_false_on_error(mocker):
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system import \
        wait_for_update

    mocker.patch('ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system.sleep')
    mocker.patch(
        'ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system.get_upgrade_status',
        return_value={'status': 'error', 'log': 'boom'},
    )

    module = MockSystemModule(wait_timeout=30, action='upgrade', poll_interval=0)
    assert wait_for_update(module=module, s=object()) is False


def test_wait_for_update_raises_on_timeout(mocker):
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system import \
        wait_for_update

    mocker.patch('ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system.sleep')
    mocker.patch(
        'ansible_collections.oxlorg.opnsense.plugins.module_utils.helper.system.get_upgrade_status',
        return_value={'status': 'running'},
    )

    module = MockSystemModule(wait_timeout=0, action='update', poll_interval=0)
    with pytest.raises(TimeoutError):
        wait_for_update(module=module, s=object())
