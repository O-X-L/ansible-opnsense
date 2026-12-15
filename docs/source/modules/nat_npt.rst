.. _modules_nat_npt:

.. include:: ../_include/head.rst

=========
NAT NPTv6
=========

**STATE**: unstable

**TESTS**: `Playbook <https://github.com/O-X-L/ansible-opnsense/blob/latest/tests/nat_npt.yml>`_

**API Docs**: `Core - Firewall <https://docs.opnsense.org/development/api/core/firewall.html>`_

**Service Docs**: `NPTv6 <https://docs.opnsense.org/manual/nptv6.html>`_

Contribution
************

Thanks to `@Pablo1 <https://github.com/Pablo1>`_ for developing this module!

----

Definition
**********

..  csv-table:: Definition
    :header: "Parameter", "Type", "Required", "Default", "Aliases", "Comment"
    :widths: 15 10 10 10 10 45

    "match_fields","list","false","['interface', 'source_net']","\-","Fields that are used to match configured rules with the running config - if any of those fields are changed, the module will think it's a new rule. At least one of: 'sequence', 'interface', 'source_net', 'destination_net', 'track_interface', 'description', 'uuid'"
    "sequence","int","false","1","seq","Sequence for rule processing, Integer between 1 and 99999"
    "log","boolean","false","true","l","If rule matches should be shown in the firewall logs"
    "interface","string","false for deletion, else true","\-","i, int","The interface to use this rule on, for example 'wan'"
    "source_net","string","false for deletion, else true","\-","internal, internal_prefix","The internal IPv6 prefix that is translated"
    "destination_net","string","false","''","external, external_prefix","The external IPv6 prefix to translate to. Leave it empty to use the prefix of the 'track_interface'. Set either this or 'track_interface'."
    "track_interface","string","false","''","trackif","Use the dynamic prefix of this interface as the external prefix. The interface must track the rule 'interface' (IPv6 'Track Interface'), and the rule 'interface' must use DHCPv6. Set either this or 'destination_net'."
    "categories","list","false","[]","\-","List of firewall rule categories by name. The names are resolved from the categories of an existing NPTv6 rule, so the first NPTv6 rule on a firewall cannot have categories."
    "description","string","false","\-","desc, name","Description for the rule"
    "state","string","false","'present'","st","State of the rule. One of: 'present', 'absent'"
    "enabled","boolean","false","true","en","If the rule should be en- or disabled"
    "uuid","string","false","\-","\-","Optionally you can supply the uuid of an existing rule"
    "reload","boolean","false","true","apply", .. include:: ../_include/param_reload.rst

.. include:: ../_include/param_basic.rst

----

Usage
*****

NPTv6 translates one IPv6 prefix to another (RFC 6296), for example a ULA prefix to a global prefix. See: `OPNsense Documentation <https://docs.opnsense.org/manual/nptv6.html>`_

With a dynamic prefix from your ISP, set 'track_interface' instead of 'destination_net'. The external prefix then follows a prefix change. OPNsense accepts an interface whose IPv6 tracks the rule 'interface', or the rule 'interface' itself if it has a prefix ID.

----

Examples
********

.. code-block:: yaml

    - hosts: firewalls
      connection: local
      gather_facts: false
      module_defaults:
        group/oxlorg.opnsense.all:
          firewall: 'opnsense.template.opnsense.oxl.app'
          api_credential_file: '/home/guy/.secret/opn.key'

        oxlorg.opnsense.list:
          target: 'nat_npt'

      tasks:
        # add optional parameters commented-out
        # required ones normally
        # add their default values to get a brief overview of how the module works
        - name: Example
          oxlorg.opnsense.nat_npt:
            #sequence: 1
            #log: true
            interface: 'wan'
            source_net: 'fd00:1234::/64'
            #destination_net: ''
            track_interface: 'opt1'
            #categories: []
            description: 'Translate the ULA of the VPN to the delegated prefix of opt1'
            #match_fields: ['interface', 'source_net']
            # enabled: true
            # state: 'absent'
            # debug: false

        - name: Adding a static mapping
          oxlorg.opnsense.nat_npt:
            interface: 'wan'
            source_net: 'fd00:5678::/64'
            destination_net: '2001:db8:5678::/64'
            description: 'Static NPTv6 mapping'

        - name: Listing rules
          oxlorg.opnsense.list:
          #  target: 'nat_npt'
          register: existing_npt

        - name: Printing
          ansible.builtin.debug:
            var: existing_npt.data
