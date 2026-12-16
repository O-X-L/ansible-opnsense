from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_ONLY_MOD_ARG


DNSMASQ_HOST_MOD_ARGS = dict(
    description=dict(
        type='str', required=True, aliases=['desc'],
        description='DHCP host description.',
    ),
    host=dict(
        type='str', required=False, aliases=['h'],
        description='Name of the host, without the domain part.',
    ),
    domain=dict(
        type='str', required=False, aliases=['d'],
        description='Domain of the host.',
    ),
    local=dict(
        type='bool', required=False, default=False,
        description='Set the domain as local.',
    ),
    ip=dict(
        type='list', elements='str', required=False, default=[],
        description='IP addresses of the host.',
    ),
    aliases=dict(
        type='list', elements='str', required=False, default=[],
        description='Adds additional static A, AAAA and PTR records for the given alternative names (FQDN).',
    ),
    cnames=dict(
        type='list', elements='str', required=False, default=[],
        description='Adds additional CNAME records for the given alternative names.',
    ),
    # DHCP
    client_id=dict(
        type='str', required=False,
        description='DHCP boot server address.',
    ),
    hardware_addr=dict(
        type='list', elements='str', required=False, aliases=['mac'], default=[],
        description='Hardware address of the client.',
    ),
    lease_time=dict(
        type='int', required=False,
        description='Time the lease is valid.',
    ),
    ignore=dict(
        type='bool', required=False, default=False,
        description='Ignore any DHCP packets of this host.',
    ),
    set_tag=dict(
        type='str', required=False,
        description='Tag to set for matching requests.',
    ),
    comments=dict(
        type='str', required=False,
        description='A comment for your reference (not parsed).',
    ),
    **STATE_ONLY_MOD_ARG,
)

DNSMASQ_OPTION_MOD_ARGS = dict(
    description=dict(
        type='str', required=True, aliases=['desc'],
        description='DHCP option description.',
    ),
    type=dict(
        type='str', required=False, options=['set', 'match'], default='set',
        description='"Set" to send it to a client in a DHCP offer or '
                    '"Match" to dynamically tag clients that send it in the initial DHCP request.',
    ),
    option=dict(
        type='int', required=False,
        description='DHCPv4 option to offer to the client.',
    ),
    option6=dict(
        type='int', required=False,
        description='DHCPv6 option to offer to the client.',
    ),
    interface=dict(
        type='str', required=False, aliases=['int'],
        description='Interface this options is set for.',
    ),
    tag=dict(
        type='list', elements='str', required=False, default=[], aliases=['t'],
        description='DHCP option is only sent when all the tags do match.',
    ),
    set_tag=dict(
        type='str', required=False,
        description='Tag to set for matching requests.',
    ),
    value=dict(
        type='str', required=False,
        description='Value (or values) to send to the client. '
                    'When using "Match", leave empty to match on the option only.',
    ),
    force=dict(
        type='bool', required=False, default=False,
        description='Always send the option, also when the client does not ask for it.',
    ),
    match_fields=dict(
        type='list', required=False, elements='str',
        description='Fields that are used to match configured options with the running config - '
                    "if any of those fields are changed, the module will think it's a new entry. "
                    "Note: 'interface' is matched by its key (e.g. 'lan'), as returned by the list module.",
        choices=['description', 'interface', 'option', 'option6', 'tag'],
        default=['description'],
    ),
    **STATE_ONLY_MOD_ARG,
)
