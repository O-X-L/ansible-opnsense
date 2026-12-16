#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright: (C) 2025, Pascal Rath <contact+opnsense@OXL.at>
# GNU General Public License v3.0+ (see https://www.gnu.org/licenses/gpl-3.0.txt)

# see: https://docs.opnsense.org/development/api/plugins/quagga.html

from ansible.module_utils.basic import AnsibleModule

from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.handler import \
    module_dependency_error, MODULE_EXCEPTIONS

try:
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.base.wrapper import module_wrapper
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
        OPN_MOD_ARGS, STATE_MOD_ARG, RELOAD_MOD_ARG
    from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.frr_bgp_neighbor import Neighbor

except MODULE_EXCEPTIONS:
    module_dependency_error()


# DOCUMENTATION = 'https://ansible-opnsense.oxl.app/modules/frr_bgp.html#oxlorg-opnsense-frr-bgp-neighbor'
# EXAMPLES = 'https://ansible-opnsense.oxl.app/modules/frr_bgp.html#id2'


def run_module():
    module_args = dict(
        ip=dict(
            type='str', required=False,
            aliases=['neighbor', 'peer', 'peer_ip', 'address'],
        ),
        as_number=dict(
            type='int', required=False, aliases=['as', 'as_nr', 'remote_as']
        ),
        local_as=dict(
            type='int', required=False, aliases=['local_as_number'],
            description='Optional local AS to present to this specific neighbor.'
        ),
        local_as_options=dict(
            type='str', required=False, default='',
            choices=['', 'no-prepend', 'no-prepend replace-as'],
            description="Options for the local AS, only valid together with 'local_as'. "
                        "'no-prepend' = no-prepend, 'no-prepend replace-as' = no-prepend replace-as"
        ),
        remote_as_mode=dict(
            type='str', required=False, aliases=['as_mode'],
            choices=['internal', 'external'],
            description='Set a (MD5-hashed) password for BGP authentication.'
        ),
        password=dict(
            type='str', required=False, aliases=['pwd'], no_log=True,
            description='Set a (MD5-hashed) password for BGP authentication.'
        ),
        weight=dict(type='int', required=False),
        local_ip=dict(
            type='str', required=False, aliases=['local'],
            description='Set the local IP connecting to the neighbor. '
                        'This is only required for BGP authentication.'
        ),
        source_int=dict(
            type='str', required=False,
            aliases=['update_source', 'update_src', 'src_int'],
            description='Physical name of the IPv4 interface facing the peer'
        ),
        ipv6_link_local_int=dict(
            type='str', required=False,
            aliases=['link_local_int', 'ipv6_ll_int', 'v6_ll_int'],
            description='Interface to use for IPv6 link-local neighbours'
        ),
        next_hop_self=dict(
            type='bool', required=False, default=False, aliases=['nhs']
        ),
        next_hop_self_all=dict(
            type='bool', required=False, default=False, aliases=['nhsa'],
            description='Add the parameter "all" after next-hop-self command'
        ),
        multi_hop=dict(
            type='bool', required=False, default=False,
            description='Specifying ebgp-multihop allows sessions with '
                        'eBGP neighbors to establish when they are multiple '
                        'hops away. When the neighbor is not directly connected '
                        'and this knob is not enabled, the session will not establish.'
        ),
        family=dict(
            type='list', elements='str', required=False, choices=['ipv4', 'ipv6'],
            aliases=['address_family'],
            description='Address families to activate for this neighbor. '
                        'Defaults to the family of the neighbor IP'
        ),
        multi_protocol=dict(
            type='bool', required=False,
            description="Deprecated: replaced by 'family' in os-frr 2.0 (OPNsense 26.7). "
                        "'true' is the same as setting 'family' to both 'ipv4' and 'ipv6'"
        ),
        rrclient=dict(
            type='bool', required=False, default=False,
            aliases=['route_reflector_client']
        ),
        soft_reconfiguration_inbound=dict(
            type='bool', required=False, default=False, aliases=['soft_reconfig_in'],
            description='Allows policy changes without resetting the session by storing inbound updates.'
        ),
        bfd=dict(
            type='bool', required=False, default=False,
            description='Enable BFD support for this neighbor.'
        ),
        bfd_strict=dict(
            type='bool', required=False, default=False,
            description='Strict mode requires the BFD session to be established before allowing BGP '
                        'to connect. If BFD goes down, BGP immediately closes the session. '
                        "Requires 'bfd' to be enabled."
        ),
        send_default_route=dict(
            type='bool', required=False, default=False, aliases=['default_originate'],
        ),
        as_override=dict(
            type='bool', required=False, default=False, aliases=['asoverride'],
            description='Override AS number of the originating router with the local '
                        'AS number. This command is only allowed for eBGP peers.'
        ),
        remove_private_as=dict(
            type='str', required=False, default='',
            choices=['', 'remove_private', 'remove_all', 'replace_private', 'replace_all'],
            description='Configure how private AS numbers are propagated in outbound updates. '
                        "'remove_private' = remove-private-AS, 'remove_all' = remove-private-AS all, "
                        "'replace_private' = remove-private-AS replace-AS, "
                        "'replace_all' = remove-private-AS all replace-AS"
        ),
        allow_as_in=dict(
            type='str', required=False, default='', aliases=['allowas_in'],
            choices=['', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'origin'],
            description='Accept incoming routes with an AS path containing the own AS number - '
                        "up to the given number of times, or only if it is the originating AS ('origin')."
        ),
        disable_connected_check=dict(
            type='bool', required=False, default=False,
            description='Allow peerings between directly connected eBGP peers using '
                        'loopback addresses.'
        ),
        attribute_unchanged=dict(
            type='str', required=False, default='', choices=['', 'as-path', 'next-hop', 'med'],
            description='Keep the given attribute unchanged in updates to the neighbor.'
        ),
        capabilities=dict(
            type='list', elements='str', required=False, default=[],
            choices=['extended-nexthop', 'dynamic', 'fqdn', 'link-local'],
            description='Additional capabilities this neighbor may negotiate with its peer.'
        ),
        keepalive=dict(
            type='int', required=False, default=60, aliases=['keep_alive'],
            description='Keepalive timer to check if the neighbor is still up.'
        ),
        hold_down=dict(
            type='int', required=False, default=180, aliases=['holddown'],
            description='The time in seconds when a neighbor is considered dead. '
                        'This is usually 3 times the keepalive timer'
        ),
        connect_timer=dict(
            type='int', required=False, aliases=['connecttimer'],
            description='The time in seconds how fast a neighbor tries to reconnect.'
        ),
        description=dict(type='str', required=False, aliases=['desc']),
        prefix_list_in=dict(
            type='str', required=False, aliases=['prefix_in', 'pre_in']
        ),
        prefix_list_out=dict(
            type='str', required=False, aliases=['prefix_out', 'pre_out']
        ),
        route_map_in=dict(
            type='str', required=False, aliases=['map_in', 'rm_in']
        ),
        route_map_out=dict(
            type='str', required=False, aliases=['map_out', 'rm_out']
        ),
        peer_group=dict(
            type='str', required=False, aliases=['peergroup', 'group'],
            description='Name of the peer group this neighbor belongs to.'
        ),
        match_fields=dict(
            type='list', required=False, elements='str',
            description='Fields that are used to match configured neighbors with the running config - '
                        "if any of those fields are changed, the module will think it's a new entry",
            choices=[
                'ip', 'as_number', 'weight', 'local_ip', 'source_int',
                'ipv6_link_local_int', 'disable_connected_check', 'description',
                'prefix_list_in', 'prefix_list_out', 'route_map_in', 'route_map_out',
            ],
            default=['ip', 'description'],
        ),
        **STATE_MOD_ARG,
        **RELOAD_MOD_ARG,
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

    module_wrapper(Neighbor(module=module, result=result))
    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()
