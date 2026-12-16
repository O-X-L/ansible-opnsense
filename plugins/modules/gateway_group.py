#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright: (C) 2026, Pascal Rath <contact+opnsense@OXL.at>
# GNU General Public License v3.0+ (see https://www.gnu.org/licenses/gpl-3.0.txt)

# see: https://docs.opnsense.org/development/api/core/routing.html

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.handler import \
    module_dependency_error, MODULE_EXCEPTIONS

try:
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
        OPN_MOD_ARGS, STATE_ONLY_MOD_ARG, RELOAD_MOD_ARG
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.gateway_group import GatewayGroup

except MODULE_EXCEPTIONS:
    module_dependency_error()


# DOCUMENTATION = 'https://ansible-opnsense.oxl.app/modules/routing.html'
# EXAMPLES = 'https://ansible-opnsense.oxl.app/modules/routing.html'


def run_module():
    module_args = dict(
        name=dict(
            type='str', required=True, aliases=['n'],
            description='Name of the gateway group'
        ),
        description=dict(type='str', required=False, aliases=['desc']),
        trigger=dict(
            type='str', required=False, default='down',
            choices=['down', 'downloss', 'downlatency', 'downlosslatency'],
            description='Trigger level that will mark the gateway group as down: "down" (member down), '
                        '"downloss" (packet loss), "downlatency" (high latency) or '
                        '"downlosslatency" (packet loss and high latency)'
        ),
        pool_opts=dict(
            type='str', required=False, default='',
            choices=['', 'round-robin', 'round-robin sticky-address'],
            description='Pool options: "round-robin" or "round-robin sticky-address". '
                        'Leave empty for the default behaviour'
        ),
        tier1=dict(
            type='list', required=False, elements='str', default=[],
            description='Gateways to use in tier 1 of the group'
        ),
        tier2=dict(
            type='list', required=False, elements='str', default=[],
            description='Gateways to use in tier 2 of the group'
        ),
        tier3=dict(
            type='list', required=False, elements='str', default=[],
            description='Gateways to use in tier 3 of the group'
        ),
        tier4=dict(
            type='list', required=False, elements='str', default=[],
            description='Gateways to use in tier 4 of the group'
        ),
        tier5=dict(
            type='list', required=False, elements='str', default=[],
            description='Gateways to use in tier 5 of the group'
        ),
        match_fields=dict(
            type='list', required=False, elements='str',
            description='Fields that are used to match configured gateway groups with the running config - '
                        "if any of those fields are changed, the module will think it's a new group",
            choices=['name', 'description'],
            default=['name'],
        ),
        **RELOAD_MOD_ARG,
        **STATE_ONLY_MOD_ARG,
        **OPN_MOD_ARGS,
    )

    result = dict(
        changed=False,
        diff={
            'before': {},
            'after': {},
        }
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
    )

    module_wrapper(GatewayGroup(module=module, result=result))
    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()
