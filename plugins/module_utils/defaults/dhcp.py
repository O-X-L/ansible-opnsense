from ansible_collections.oxlorg.opnsense.plugins.module_utils.defaults.main import \
    STATE_MOD_ARG


DHCP_RESERVATION_MOD_ARGS = dict(
    ip=dict(
        type='str', required=True, aliases=['ip_address'],
        description='IP address to offer to the client',
    ),
    mac=dict(
        type='str', required=False, aliases=['mac_address'],
        description='MAC/Ether address of the client in question',
    ),
    subnet=dict(
        type='str', required=False,
        description='Subnet this reservation belongs to',
    ),
    hostname=dict(
        type='str', required=False,
        description='Offer a hostname to the client',
    ),
    description=dict(type='str', required=False, aliases=['desc']),
    ipv=dict(type='int', required=False, default=4, choices=[4, 6], aliases=['ip_version']),
    **STATE_MOD_ARG,
)
