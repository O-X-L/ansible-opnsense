#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright: (C) 2026, Pablo1
# GNU General Public License v3.0+ (see https://www.gnu.org/licenses/gpl-3.0.txt)

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.handler import \
    module_dependency_error, MODULE_EXCEPTIONS

try:
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.rule import \
        RULE_MOD_ARGS, RULE_MOD_ARG_ALIASES
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
        OPN_MOD_ARGS, STATE_MOD_ARG, RELOAD_MOD_ARG
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.nat_npt import Npt

except MODULE_EXCEPTIONS:
    module_dependency_error()


# DOCUMENTATION = 'https://ansible-opnsense.oxl.app/modules/nat_npt.html'
# EXAMPLES = 'https://ansible-opnsense.oxl.app/modules/nat_npt.html'


def run_module():
    shared_rule_args = {
        'log': RULE_MOD_ARGS['log'],
        'sequence': RULE_MOD_ARGS['sequence'],
        'categories': RULE_MOD_ARGS['categories'],
        'description': RULE_MOD_ARGS['description'],
        'uuid': RULE_MOD_ARGS['uuid'],
    }

    module_args = dict(
        interface=dict(
            type='str', required=False, aliases=RULE_MOD_ARG_ALIASES['interface'],
            description='Interface to use this rule on',
        ),
        source_net=dict(
            type='str', required=False, aliases=['internal', 'internal_prefix'],
            description='Internal IPv6 prefix that is translated',
        ),
        destination_net=dict(
            type='str', required=False, default='', aliases=['external', 'external_prefix'],
            description='External IPv6 prefix to translate to. Leave empty to use the prefix of the '
                        "'track_interface'",
        ),
        track_interface=dict(
            type='str', required=False, default='', aliases=['trackif'],
            description="Use the dynamic prefix of this interface as the external prefix. The interface must "
                        "track the rule 'interface' (IPv6 'Track Interface'). Only allowed without a "
                        "'destination_net'",
        ),
        match_fields=dict(
            type='list', required=False, elements='str',
            description='Fields that are used to match configured rules with the running config - '
                        "if any of those fields are changed, the module will think it's a new rule",
            choices=[
                'sequence', 'interface', 'source_net', 'destination_net', 'track_interface', 'description', 'uuid',
            ],
            default=['interface', 'source_net']
        ),
        **shared_rule_args,
        **RELOAD_MOD_ARG,
        **STATE_MOD_ARG,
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

    module_wrapper(Npt(module=module, result=result))
    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()
