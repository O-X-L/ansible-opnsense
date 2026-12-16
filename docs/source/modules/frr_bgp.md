# FRR BGP

**STATE**: stable

**TESTS**: [frr_bgp_general](https://github.com/O-X-L/ansible-opnsense/blob/latest/tests/frr_bgp_general.yml) | 
[frr_bgp_neighbor](https://github.com/O-X-L/ansible-opnsense/blob/latest/tests/frr_bgp_neighbor.yml) | 
[frr_bgp_prefix_list](https://github.com/oxlorg/collection_opnsense/blob/latest/tests/frr_bgp_prefix_list.yml) | 
[frr_bgp_route_map](https://github.com/oxlorg/collection_opnsense/blob/latest/tests/frr_bgp_route_map.yml) | 
[frr_bgp_community_list](https://github.com/oxlorg/collection_opnsense/blob/latest/tests/frr_bgp_community_list.yml) | 
[frr_bgp_as_path](https://github.com/oxlorg/collection_opnsense/blob/latest/tests/frr_bgp_as_path.yml) |
[frr_bgp_redistribution](https://github.com/oxlorg/collection_opnsense/blob/latest/tests/frr_bgp_redistribution.yml) |
[frr_bgp_peer_group](https://github.com/oxlorg/collection_opnsense/blob/latest/tests/frr_bgp_peer_group.yml)

**API Docs**: [Plugins - Quagga](https://docs.opnsense.org/development/api/plugins/quagga.html)

**Service Docs**: [Dynamic Routing](https://docs.opnsense.org/manual/dynamic_routing.html)

**FRR Docs**: [FRRouting](https://docs.frrouting.org/) (_make sure you are looking at the current OPNsense package version!_)

## Contribution

Thanks to [@Rath](https://github.com/superstes) for developing these modules!

## Sponsoring

Thanks to [@telmich](https://github.com/telmich) for sponsoring the development of these modules!

----

## Prerequisites

You need to install the FRR plugin:
```
os-frr
```

You can also install it using the [package module](https://ansible-opnsense.oxl.app/modules/package.html).

----

## Info

Since OPNsense 26.7 (os-frr 2.0) the 'Multi-Protocol' toggle of a neighbor is replaced by its address families ('family' of `oxlorg.opnsense.frr_bgp_neighbor`).

Route-maps match as-path and community-lists by their number and prefix-lists by their name. All entries sharing that number or name form one list, so a route-map links the whole list, whichever of its entries you name. Since OPNsense 26.7 the API also shows only one entry per list, and the route-map module compares the linked lists instead of the single entries.

Since OPNsense 26.7 the router ID must be an IPv4 address and the advertised networks must be valid networks in CIDR notation with all host bits set to zero (e.g. '10.0.0.0/24', not '10.0.0.1/24').

----

## Definition

For basic parameters see: [Basics](https://ansible-opnsense.oxl.app/usage/2_basic.html)

### oxlorg.opnsense.frr_bgp_general

| Parameter            | Type    | Required | Default value | Aliases       | Comment                                                                                                                                                                                                                                                                                                                                                                 |
|:---------------------|:--------|:---------|:--------------|:--------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| as_number            | integer | true     | -             | as, as_nr     | BGP AS-Number                                                                                                                                                                                                                                                                                                                                                           |
| distance             | integer | false    | -             | -             | Adjust BGP administrative distance, typically set to 20. Useful if you want to prefer OSPF-learned routes.                                                                                                                                                                                                                                                              |
| id                   | string  | false    | -             | router_id     | In some cases it might be clearer to set a fixed router-id. (_4-byte field/IPv4 Address_)                                                                                                                                                                                                                                                                               |                                                                                                                                                  |
| graceful             | boolean | false    | -             | -             | BGP graceful restart functionality as defined in RFC-4724 defines the mechanisms that allows BGP speaker to continue to forward data packets along known routes while the routing protocol information is being restored.                                                                                                                                               |                                                                                                                                                  |
| networks             | list    | false    | -             | nets          | Select the network to advertise, you have to set a Null route via System -> Routes. Networks in CIDR notation with all host bits set to zero, like '10.0.0.0/24'                                                                                                                                                                                                       |                                                                                                                                                  |
| network_import_check | boolean | false    | true          | network_check | When enabled (default), BGP only announces networks set at 'Network' if they are present in the routers routing table (alternatively, you can also set a null-route via System -> Routes). If disabled, all configured networks will be announced.                                                                                                                      |
| log_neighbor_changes | boolean | false    | false         | log_neigh     | Enable extended logging of BGP neighbor changes.                                                                                                                                                                                                                                                                                                                        |
| enforce_first_as     | boolean | false    | true          | -             | Deny an update received from an external BGP (eBGP) peer that does not list its autonomous system number at the beginning of the AS_PATH in the incoming update.                                                                                                                                                                                                        |
| bestpath             | list    | false    | -             | -             | Route selection modifiers that influence the best path. One or more of: 'as-path confed', 'as-path multipath-relax', 'compare-routerid', 'peer-type multipath-relax', 'aigp', 'med missing-as-worst'.                                                                                                                                                                    |
| maximum_paths        | integer | false    | -             | max_paths     | Maximum number of equal-cost paths for eBGP multipath (ECMP). Between 1 and 128, leave empty to use the FRR default (1).                                                                                                                                                                                                                                               |
| maximum_paths_ibgp   | integer | false    | -             | max_paths_ibgp | Maximum number of equal-cost paths for iBGP multipath (ECMP). Between 1 and 128, leave empty to use the FRR default (1).                                                                                                                                                                                                                                               |
| reload               | boolean | false    | true          | -             | If the running config should be reloaded on change - this will take some time. You might want to reload it 'manually' after all changes are done => using the [reload module](https://ansible-opnsense.oxl.app/general/reload.html).                                                                                                                                   |
| enabled              | boolean | false    | true          | -             | En- or disable the service                                                                                                                                                                                                                                                                                                                                              |

### oxlorg.opnsense.frr_bgp_neighbor

| Parameter           | Type    | Required                           | Default value | Aliases                                | Comment                                                                                                                                                                                                                                                                                                                                                               |
|:--------------------|:--------|:-----------------------------------|:--------------|:---------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| match_fields     | string | false    | ['ip', 'description']              | -                                      | Fields that are used to match configured neighbor with the running config - if any of those fields are changed, the module will think it's a new entry. At least one of: 'ip', 'as_number', 'weight', 'local_ip', 'source_int', 'ipv6_link_local_int', 'disable_connected_check', 'description', 'prefix_list_in', 'prefix_list_out', 'route_map_in', 'route_map_out' |
| as_number           | string  | false for state changes, else true | -             | as, as_nr, remote_as                   | BGP AS-Number of the neighbor                                                                                                                                                                                                                                                                                                                                         |
| local_as            | integer | false                              | -             | local_as_number                        | Optional local AS to present to this specific neighbor. Integer between 1 and 4294967295                                                                                                                                                                                                                                                                              |
| local_as_options    | string  | false                              | -             | -                                      | Options for the local AS, only valid together with 'local_as'. One of: 'no-prepend', 'no-prepend replace-as'                                                                                                                                                                                                                                                         |
| ip                  | string  | false for state changes, else true | -             | peer, peer_ip, address, neighbor       | IP-address of the neighbor                                                                                                                                                                                                                                                                                                                                            |
| password            | string  | false                              | -             | pwd                                    | Set a (MD5-hashed) password for BGP authentication                                                                                                                                                                                                                                                                                                                    |
| weight              | integer | false                              | -             | -                                      | Specify a default weight value for the neighbor’s routes. Integer between 0 and 65535                                                                                                                                                                                                                                                                                 |
| local_ip            | string  | false                              | -             | local                                  | Set the local IP connecting to the neighbor. This is only required for BGP authentication.                                                                                                                                                                                                                                                                            |
| source_int          | string  | false                              | -             | src_int, update_src, update_source     | Physical name of the IPv4 interface facing the peer. You must provide the network port as shown in 'Interface - Assignments - Interface ID (in brackets)'                                                                                                                                                                                                             |
| ipv6_link_local_int | string  | false                              | -             | v6_ll_int, ipv6_ll_int, link_local_int | Interface to use for IPv6 link-local neighbours. You must provide the network port as shown in 'Interface - Assignments - Interface ID (in brackets)'                                                                                                                                                                                                                                                                                                                     |
| next_hop_self                    | boolean | false                              | false         | nhs                                    |                                                                                                                                                                                                                                                                                                                                                                       |
| next_hop_self_all                    | boolean | false                              | false         | nhsa                                   | Add the parameter "all" after next-hop-self command                                                                                                                                                                                                                                                                                                                   |
| multi_hop                    | boolean | false                              | false         | -                                      | Specifying ebgp-multihop allows sessions with eBGP neighbors to establish when they are multiple hops away. When the neighbor is not directly connected and this knob is not enabled, the session will not establish.                                                                                                                                                 |
| family                    | list    | false                              | the family of 'ip'         | address_family                                      | Address families to activate for this neighbor. One or both of: 'ipv4', 'ipv6'. Replaces 'multi_protocol' since OPNsense 26.7 |
| multi_protocol                    | boolean | false                              | -         | -                                      | Deprecated, use 'family'. 'true' is the same as setting 'family' to both 'ipv4' and 'ipv6'. Cannot be combined with 'family' |
| rrclient                    | boolean | false                              | false         | route_reflector_client                 |                                                                                                                                                                                                                                                                                                                                                                       |
| soft_reconfiguration_inbound | boolean | false                            | false         | soft_reconfig_in                       | Allows policy changes without resetting the session by storing inbound updates                                                                                                                                                                                                                                                                                       |
| bfd                    | boolean | false                              | false         | -                                      | Enable BFD support for this neighbor                                                                                                                                                                                                                                                                                                                                  |
| bfd_strict             | boolean | false                              | false         | -                                      | Strict mode requires the BFD session to be established before allowing BGP to connect. If BFD goes down, BGP immediately closes the session. Requires 'bfd' to be enabled                                                                                                                                                                                            |
| send_default_route                    | boolean | false                              | false         | default_originate                      |                                                                                                                                                                                                                                                                                                                                                                       |
| as_override                    | boolean | false                              | false         | asoverride                             | Override AS number of the originating router with the local AS number. This command is only allowed for eBGP peers                                                                                                                                                                                                                                                    |
| remove_private_as      | string  | false                              | -             | -                                      | Configure how private AS numbers are propagated in outbound updates. One of: 'remove_private' (remove-private-AS), 'remove_all' (remove-private-AS all), 'replace_private' (remove-private-AS replace-AS), 'replace_all' (remove-private-AS all replace-AS)                                                                                                              |
| allow_as_in            | string  | false                              | -             | allowas_in                             | Accept incoming routes with an AS path containing the own AS number - up to the given number of times ('1'..'10'), or only if it is the originating AS ('origin')                                                                                                                                                                                                   |
| disable_connected_check                    | boolean | false                              | false         | asoverride                             | Allow peerings between directly connected eBGP peers using loopback addresses                                                                                                                                                                                                                                                                                         |
| attribute_unchanged    | string  | false                              | -             | -                                      | Keep the given attribute unchanged in updates to the neighbor. One of: 'as-path', 'next-hop', 'med'                                                                                                                                                                                                                                                                 |
| capabilities           | list    | false                              | -             | -                                      | Additional capabilities this neighbor may negotiate with its peer. One or more of: 'extended-nexthop', 'dynamic', 'fqdn', 'link-local'                                                                                                                                                                                                                               |
| keepalive                    | integer | false                              | 60            | keep_alive                             | Keepalive timer to check if the neighbor is still up. Integer between 1 and 1000                                                                                                                                                                                                                                                                                      |
| hold_down                    | integer | false                              | 180           | holddown                               | The time in seconds when a neighbor is considered dead. This is usually 3 times the keepalive timer. Integer between 3 and 3000                                                                                                                                                                                                                                       |
| connect_timer                    | integer | false                              | -             | connecttimer                           | The time in seconds how fast a neighbor tries to reconnect. Integer between 1 and 65000                                                                                                                                                                                                                                                                               |
| description  | string          | false    | -                     | desc                                   | Optional description for the neighbor                                                                                                                                                                                                                                                                                                                                 |
| prefix_list_in                    | string  | false                              | -             | prefix_in, pre_in                      | Prefix-List for inbound direction                                                                                                                                                                                                                                                                                                                                     |
| prefix_list_out                    | string  | false                              | -             | prefix_out, pre_out                    | Prefix-List for outbound direction                                                                                                                                                                                                                                                                                                                                    |
| route_map_in                    | string  | false                              | -             | map_in, rm_in                          | Route-Map for inbound direction                                                                                                                                                                                                                                                                                                                                       |
| route_map_out                    | string  | false                              | -             | map_out, rm_out                        | Route-Map for outbound direction                                                                                                                                                                                                                                                                                                                                       |
| peer_group              | string  | false                              | -             | peergroup, group                       | Name of the peer group this neighbor belongs to                                                                                                                                                                                                                                                                                                                        |
| reload       | boolean | false    | true                 | -       | If the running config should be reloaded on change - this will take some time. You might want to reload it 'manually' after all changes are done => using the [reload module](https://ansible-opnsense.oxl.app/general/reload.html). |

### oxlorg.opnsense.frr_bgp_prefix_list

| Parameter    | Type    | Required                             | Default value | Aliases              | Comment                                                                                                                                                                                                                                                          |
|:-------------|:--------|:-------------------------------------|:--------------|:---------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| name           | string  | true                                 | -             | -                    | Name to identify the prefix-list by - used in combination with its sequence number. Maximum length = 64                                                                                                                                                          |
| seq  | integer | true                                 | -             | sequence, seq_number | Sequence number for the prefix-list                                                                                                                                                                                                                              |                                                                                                                                                  |
| network  | string  | false for state changes, else true   | -             | net                  |                                                                                                                                                                                                                                                                  |                                                                                                                                                  |
| action  | string  | false for state changes, else true   | -             | -                    | Set permit for match or deny to negate the rule. One of: 'permit', 'deny'                                                                                                                                                                                        |                                                                                                                                                  |
| description  | string  | false                                | -             | -                    | Optional description                                                                                                                                                                                                                                             |                                                                                                                                                  |
| version  | string  | false                                | IPv4          | ipv                  | IP-version to use. One of: IPv4, IPv6                                                                                                                                                                                                                            |                                                                                                                                                  |
| reload       | boolean | false                                | true          | -                    | If the running config should be reloaded on change - this will take some time. You might want to reload it 'manually' after all changes are done => using the [reload module](https://ansible-opnsense.oxl.app/general/reload.html). |

### oxlorg.opnsense.frr_bgp_route_map

| Parameter    | Type    | Required | Default value | Aliases     | Comment                                                                                                                                                                                                                                                                                                                                      |
|:-------------|:--------|:---------|:--------------|:------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| name           | string  | true     | -             | -           | Name to identify the route-map by. Maximum length = 64                                                                                                                                                                                                                                                                                       |
| id  | integer | false for state changes, else true    | -             | -           | Route-map ID between 10 and 99. Be aware that the sorting will be done under the hood, so when you add an entry between it get's to the right position                                                                                                                                                                                       |                                                                                                                                                  |
| action  | string  | false for state changes, else true    | -             | -           | Set permit for match or deny to negate the rule. One of: 'permit', 'deny'                                                                                                                                                                                                                                                                    |                                                                                                                                                  |
| description  | string  | false    | -             | -           | Optional description                                                                                                                                                                                                                                                                                                                         |                                                                                                                                                  |
| as_path_list  | list    | false    | -             | as_path     | List of as-path entries to link, by their description. The route-map matches the whole as-path list with the entry's number                                                                                                                                                                                                                                                                                                          |                                                                                                                                                  |
| prefix_list  | dict    | false    | -             | pre, prefix | Dictionary of prefixes to link. Per example: "{prefix_name: [seq1, seq2]}" or "{'pre1': [5, 6]}" will link prefixes with the name 'pre1' and sequence 5-6                                                                                                                                                                                                                                  |                                                                                                                                                  |
| community_list  | list    | false    | -             | community   | List of community-list entries to link, by their description. The route-map matches the whole community-list with the entry's number                                                                                                                                                                                                                                                                                                   |                                                                                                                                                  |
| set  | string  | false    | -             | -           | Free text field for your set, please be careful! You can set e.g. "local-preference 300" or "community 1:1" (http://www.nongnu.org/quagga/docs/docs-multi/Route-Map-Set-Command.html#Route-Map-Set-Command)                                                                                                                                  |                                                                                                                                                  |
| reload       | boolean | false    | true          | -           | If the running config should be reloaded on change - this will take some time. You might want to reload it 'manually' after all changes are done => using the [reload module](https://ansible-opnsense.oxl.app/general/reload.html).                                                                             |

### oxlorg.opnsense.frr_bgp_community_list

| Parameter      | Type    | Required | Default value | Aliases  | Comment                                                                                                                                                                                                                                                        |
|:---------------|:--------|:---------|:--------------|:---------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| description    | string  | true     | -             | desc     | Description used to identify the community-list by                                                                                                                                                                                                             |
| number         | integer | false for state changes, else true    | -             | nr       | Set the number of your Community-List. 1-99 are stardard lists while 100-500 are expanded lists                                                                                                                                                                |                                                                                                                                                  |
| seq            | integer | false for state changes, else true    | -             | sequence | The ACL sequence number (10-99)                                                                                                                                                                                                                                |                                                                                                                                                  |
| action         | string  | false for state changes, else true    | -             | -        | Set permit for match or deny to negate the rule. One of: 'permit', 'deny'                                                                                                                                                                                          |                                                                                                                                                  |
| community         | string  | false for state changes, else true    | -             | comm     | The community you want to match. You can also regex and it is not validated so please be careful                                                                                                                                                                                          |                                                                                                                                                  |
| reload         | boolean | false    | true          | -        | If the running config should be reloaded on change - this will take some time. You might want to reload it 'manually' after all changes are done => using the [reload module](https://ansible-opnsense.oxl.app/general/reload.html). |

### oxlorg.opnsense.frr_bgp_as_path

| Parameter      | Type    | Required | Default value | Aliases | Comment                                                                                                                                                                                                                                                        |
|:---------------|:--------|:---------|:--------------|:--------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| description    | string  | true     | -             | desc    | Description used to identify the as-path by                                                                                                                                                                                                                    |
| number         | integer | false for state changes, else true    | -             | nr      | The ACL rule number (10-99); keep in mind that there are no sequence numbers with AS-Path lists. When you want to add a new line between you have to completely remove the ACL                                                                                 |                                                                                                                                                  |
| action         | string  | false for state changes, else true    | -             | -       | Set permit for match or deny to negate the rule. One of: 'permit', 'deny'                                                                                                                                                                                          |                                                                                                                                                  |
| as_pattern         | string  | false for state changes, else true    | -             | as      | The AS pattern you want to match, regexp allowed (e.g. .$ or _1$). It's not validated so please be careful!  |
| reload         | boolean | false    | true          | -       | If the running config should be reloaded on change - this will take some time. You might want to reload it 'manually' after all changes are done => using the [reload module](https://ansible-opnsense.oxl.app/general/reload.html). |

### oxlorg.opnsense.frr_bgp_redistribution

| Parameter      | Type    | Required | Default value | Aliases | Comment |
|:---------------|:--------|:---------|:--------------|:--------|:--------|
| redistribution | string  | false    | -             | -       | Select routing sources to redistribute to other nodes. One of: 'ospf', 'connected', 'kernel', 'rip' or 'static'. |
| description    | string  | true     | -             | desc    | Description for this distribution. |
| route_map      | string  | false    | -             | map, rm | Optional Route-map to apply to this redistribution. |
| reload         | boolean | false    | true          | -       | If the running config should be reloaded on change - this will take some time. You might want to reload it 'manually' after all changes are done => using the [reload module](https://ansible-opnsense.oxl.app/general/reload.html). |

### oxlorg.opnsense.frr_bgp_peer_group

| Parameter          | Type    | Required                           | Default value | Aliases                            | Comment                                                                                                                                                                                                          |
|:-------------------|:--------|:-----------------------------------|:--------------|:-----------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| name               | string  | false                              | -             | -                                  | Name of the peer group. Only alphanumeric characters, dashes, underscores and dots, maximum length = 64                                                                                                                                                                                     |
| as_mode            | string  | false for state changes, else true | -             | remote_as_mode                     | If not specified will use the number specified in the 'as_number'' field, while 'external' or 'internal' will ignore it in favor of the alternative 'remote-as internal' and 'remote-as external' settings       |
| as_number          | string  | false for state changes, else true | -             | as, as_nr, remote_as               | BGP AS-Number of the peer group                                                                                                                                                                                  |
| source_int         | string  | false                              | -             | src_int, update_src, update_source | Physical name of the IPv4 interface facing the peer. You must provide the network port as shown in 'Interface - Assignments - Interface ID (in brackets)'                                                        |
| next_hop_self      | boolean | false                              | false         | nhs                                | Sets the local router as the next hop for routes advertised to the neighbor                                                                                                                                      |
| send_default_route | boolean | false                              | false         | default_originate                  | Enable sending of default routes to the peer group.                                                                                                                                                              |
| prefix_list_in     | string  | false                              | -             | prefix_in, pre_in                  | Prefix-List for inbound direction                                                                                                                                                                                |
| prefix_list_out    | string  | false                              | -             | prefix_out, pre_out                | Prefix-List for outbound direction                                                                                                                                                                               |
| route_map_in       | string  | false                              | -             | map_in, rm_in                      | Route-Map for inbound direction                                                                                                                                                                                  |
| route_map_out      | string  | false                              | -             | map_out, rm_out                    | Route-Map for outbound direction                                                                                                                                                                                 |
| reload             | boolean | false                              | true          | -             | If the running config should be reloaded on change - this will take some time. You might want to reload it 'manually' after all changes are done => using the [reload module](https://ansible-opnsense.oxl.app/general/reload.html). |

----

## Examples

### oxlorg.opnsense.frr_bgp_general

```yaml
- hosts: firewalls
  connection: local
  gather_facts: false
  module_defaults:
    group/oxlorg.opnsense.all:
      firewall: 'opnsense.template.opnsense.oxl.app'
      api_credential_file: '/home/guy/.secret/opn.key'

    oxlorg.opnsense.list:
      target: 'frr_bgp_general'

  tasks:
    - name: Example
      oxlorg.opnsense.frr_bgp_general:
        as_number: 64496
        # id: '10.0.0.1'
        # graceful: false
        # networks: []
        # enforce_first_as: true
        # bestpath: ['as-path multipath-relax', 'compare-routerid']
        # maximum_paths: 2
        # maximum_paths_ibgp: 4
        # enabled: true
        # reload: true

    - name: Configuring general settings
      oxlorg.opnsense.frr_bgp_general:
        as_number: 64496
        id: '10.0.0.1'
        graceful: true
        networks: ['10.0.10.0/24']

    - name: ECMP over two uplinks
      oxlorg.opnsense.frr_bgp_general:
        as_number: 64496
        maximum_paths: 2
        bestpath: ['as-path multipath-relax']

    - name: Disabling BGP
      oxlorg.opnsense.frr_bgp_general:
        as_number: 64496
        id: '10.0.0.1'
        graceful: true
        networks: ['10.0.10.0/24']
        enabled: false

    - name: Pulling settings
      oxlorg.opnsense.list:
      #  target: 'frr_bgp_general'
      register: existing_entries

    - name: Printing settings
      ansible.builtin.debug:
        var: existing_entries.data
```

### oxlorg.opnsense.frr_bgp_neighbor

```yaml
- hosts: firewalls
  connection: local
  gather_facts: false
  module_defaults:
    group/oxlorg.opnsense.all:
      firewall: 'opnsense.template.opnsense.oxl.app'
      api_credential_file: '/home/guy/.secret/opn.key'

    oxlorg.opnsense.frr_bgp_neighbor:
      match_fields: ['ip']

    oxlorg.opnsense.list:
      target: 'frr_bgp_neighbor'

  tasks:
    - name: Example
      oxlorg.opnsense.frr_bgp_neighbor:
        as_number: 64496
        ip: '10.0.0.1'
        # local_as: 64499
        # local_as_options: 'no-prepend replace-as'
        # password: "{{ 'random' | hash('md5') }}"
        # weight: 200
        # local_ip: '10.0.0.254'
        # source_int: 'opt1'
        # ipv6_link_local_int: 'opt1'
        # next_hop_self: false
        # next_hop_self_all: false
        # multi_hop: false
        # family: ['ipv4']
        # rrclient: false
        # soft_reconfiguration_inbound: false
        # bfd: false
        # bfd_strict: false
        # send_default_route: false
        # as_override: false
        # remove_private_as: 'replace_all'
        # allow_as_in: '3'
        # disable_connected_check: false
        # attribute_unchanged: 'next-hop'
        # capabilities: ['extended-nexthop', 'fqdn']
        # keepalive: 60
        # hold_down: 180
        # connect_timer: 30
        # description: 'test1'
        # prefix_list_in: 'prefix1'
        # prefix_list_out: 'prefix2'
        # route_map_in: 'map1'
        # route_map_out: 'map2'
        # peer_group: 'uplinks'
        # enabled: true
        # reload: true
        # match_fields: ['ip', 'description']

    - name: Neighbor in a peer group with soft reconfiguration
      oxlorg.opnsense.frr_bgp_neighbor:
        description: 'upstream'
        as_number: 64496
        ip: '10.0.0.1'
        peer_group: 'uplinks'
        soft_reconfiguration_inbound: true

    - name: Creating neighbor
      oxlorg.opnsense.frr_bgp_neighbor:
        description: 'test2'
        as_number: 64496
        ip: '10.0.0.1'
        password: "{{ 'random' | hash('md5') }}"
        weight: 200
        source_int: 'opt1'
        family: ['ipv4', 'ipv6']
        keepalive: 45
        hold_down: 135
        # match_fields: ['ip']

    - name: Disabling neighbor
      oxlorg.opnsense.frr_bgp_neighbor:
        description: 'test2'
        as_number: 64496
        ip: '10.0.0.1'
        password: "{{ 'random' | hash('md5') }}"
        weight: 200
        source_int: 'opt1'
        family: ['ipv4', 'ipv6']
        keepalive: 45
        hold_down: 135
        enabled: false
        # match_fields: ['ip']

    - name: Pulling neighbors
      oxlorg.opnsense.list:
      #  target: 'frr_bgp_neighbor'
      register: existing_entries

    - name: Printing neighbors
      ansible.builtin.debug:
        var: existing_entries.data

    - name: Removing neighbor
      oxlorg.opnsense.frr_bgp_neighbor:
        ip: '10.0.0.1'
        state: 'absent'
```

### oxlorg.opnsense.frr_bgp_prefix_list

```yaml
- hosts: firewalls
  connection: local
  gather_facts: false
  module_defaults:
    group/oxlorg.opnsense.all:
      firewall: 'opnsense.template.opnsense.oxl.app'
      api_credential_file: '/home/guy/.secret/opn.key'

    oxlorg.opnsense.list:
      target: 'frr_bgp_prefix_list'

  tasks:
    - name: Example
      oxlorg.opnsense.frr_bgp_prefix_list:
        name: 'test1'
        network: '10.0.0.0/24'
        seq: 10
        action: 'permit'
        # description: 'test1'
        # enabled: true
        # reload: true

    - name: Creating prefix-list
      oxlorg.opnsense.frr_bgp_prefix_list:
        name: 'test2'
        network: '10.0.10.0/24'
        seq: 55
        action: 'permit'

    - name: Disabling prefix-list
      oxlorg.opnsense.frr_bgp_prefix_list:
        name: 'test2'
        network: '10.0.10.0/24'
        seq: 55
        action: 'permit'
        enabled: false

    - name: Pulling prefix-lists
      oxlorg.opnsense.list:
      #  target: 'frr_bgp_prefix_list'
      register: existing_entries

    - name: Printing prefix-lists
      ansible.builtin.debug:
        var: existing_entries.data

    - name: Removing prefix-list
      oxlorg.opnsense.frr_bgp_prefix_list:
        name: 'test2'
        state: 'absent'
```

### oxlorg.opnsense.frr_bgp_route_map

```yaml
- hosts: firewalls
  connection: local
  gather_facts: false
  module_defaults:
    group/oxlorg.opnsense.all:
      firewall: 'opnsense.template.opnsense.oxl.app'
      api_credential_file: '/home/guy/.secret/opn.key'

    oxlorg.opnsense.list:
      target: 'frr_bgp_route_map'

  tasks:
    - name: Example
      oxlorg.opnsense.frr_bgp_route_map:
        name: 'test1'
        id: 55
        action: 'permit'
        # as_path_list: []
        # prefix_list: {}
        # community_list: []
        # set: ''
        # description: 'test1'
        # enabled: true
        # reload: true

    - name: Creating route-map
      oxlorg.opnsense.frr_bgp_route_map:
        name: 'test2'
        prefix_list: {'test_prefix': 50}
        id: 55
        action: 'permit'

    - name: Disabling route-map
      oxlorg.opnsense.frr_bgp_route_map:
        name: 'test2'
        prefix_list: {'test_prefix': 50}
        id: 55
        action: 'permit'
        enabled: false

    - name: Pulling route-maps
      oxlorg.opnsense.list:
      #  target: 'frr_bgp_route_map'
      register: existing_entries

    - name: Printing route-maps
      ansible.builtin.debug:
        var: existing_entries.data

    - name: Removing route-map
      oxlorg.opnsense.frr_bgp_route_map:
        name: 'test2'
        state: 'absent'
```

### oxlorg.opnsense.frr_bgp_community_list

```yaml
- hosts: firewalls
  connection: local
  gather_facts: false
  module_defaults:
    group/oxlorg.opnsense.all:
      firewall: 'opnsense.template.opnsense.oxl.app'
      api_credential_file: '/home/guy/.secret/opn.key'

    oxlorg.opnsense.list:
      target: 'frr_bgp_community_list'

  tasks:
    - name: Example
      oxlorg.opnsense.frr_bgp_community_list:
        description: 'test1'
        number: 55
        seq: 55
        action: 'permit'
        community: 'example'
        # enabled: true
        # reload: true

    - name: Creating community-list
      oxlorg.opnsense.frr_bgp_community_list:
        description: 'test2'
        number: 20
        seq: 25
        action: 'permit'
        community: 'test_community'

    - name: Disabling community-list
      oxlorg.opnsense.frr_bgp_community_list:
        description: 'test2'
        number: 20
        seq: 25
        action: 'permit'
        community: 'test_community'
        enabled: false

    - name: Pulling community-lists
      oxlorg.opnsense.list:
      #  target: 'frr_bgp_community_list'
      register: existing_entries

    - name: Printing community-lists
      ansible.builtin.debug:
        var: existing_entries.data

    - name: Removing community-list
      oxlorg.opnsense.frr_bgp_community_list:
        description: 'test2'
        state: 'absent'
```

### oxlorg.opnsense.frr_bgp_as_path

```yaml
- hosts: firewalls
  connection: local
  gather_facts: false
  module_defaults:
    group/oxlorg.opnsense.all:
      firewall: 'opnsense.template.opnsense.oxl.app'
      api_credential_file: '/home/guy/.secret/opn.key'

    oxlorg.opnsense.list:
      target: 'frr_bgp_as_path'

  tasks:
    - name: Example
      oxlorg.opnsense.frr_bgp_as_path:
        description: 'test1'
        number: 55
        action: 'permit'
        as_pattern: 'example'
        # enabled: true
        # reload: true

    - name: Creating as-path
      oxlorg.opnsense.frr_bgp_as_path:
        description: 'test2'
        number: 20
        action: 'permit'
        as_pattern: 'test_as'

    - name: Disabling as-path
      oxlorg.opnsense.frr_bgp_as_path:
        description: 'test2'
        number: 20
        action: 'permit'
        as_pattern: 'test_as'
        enabled: false

    - name: Pulling as-paths
      oxlorg.opnsense.list:
      #  target: 'frr_bgp_as_path'
      register: existing_entries

    - name: Printing as-paths
      ansible.builtin.debug:
        var: existing_entries.data

    - name: Removing as-path
      oxlorg.opnsense.frr_bgp_as_path:
        description: 'test2'
        state: 'absent'
```

### oxlorg.opnsense.frr_bgp_redistribution

```yaml
- hosts: firewalls
  connection: local
  gather_facts: false
  module_defaults:
    group/oxlorg.opnsense.all:
      firewall: 'opnsense.template.opnsense.oxl.app'
      api_credential_file: '/home/guy/.secret/opn.key'

    oxlorg.opnsense.list:
      target: 'frr_bgp_redistribution'

  tasks:
    - name: Example
      oxlorg.opnsense.frr_bgp_redistribution:
        description: 'test1'
        redistribution: ospf
        # enabled: true
        # reload: true

    - name: Creating redistribution
      oxlorg.opnsense.frr_bgp_redistribution:
        description: 'test2'
        redistribution: ospf

    - name: Disabling redistribution
      oxlorg.opnsense.frr_bgp_redistribution:
        description: 'test2'
        redistribution: ospf
        enabled: false

    - name: Pulling redistributions
      oxlorg.opnsense.list:
      #  target: 'frr_bgp_redistribution'
      register: existing_entries

    - name: Printing redistributions
      ansible.builtin.debug:
        var: existing_entries.data

    - name: Removing redistribution
      oxlorg.opnsense.frr_bgp_redistribution:
        description: 'test2'
        state: 'absent'
```

### oxlorg.opnsense.frr_bgp_peer_group

```yaml
- hosts: firewalls
  connection: local
  gather_facts: false
  module_defaults:
    group/oxlorg.opnsense.all:
      firewall: 'opnsense.template.opnsense.oxl.app'
      api_credential_file: '/home/guy/.secret/opn.key'

    oxlorg.opnsense.list:
      target: 'frr_bgp_peer_group'

  tasks:
    - name: Example
      oxlorg.opnsense.frr_bgp_peer_group:
        name: 'test1'
        # as_mode:
        as_number: 64496
        # source_int: 'opt1'
        # next_hop_self: false
        # send_default_route: false
        # prefix_list_in: 'prefix1'
        # prefix_list_out: 'prefix2'
        # route_map_in: 'map1'
        # route_map_out: 'map2'
        # enabled: true
        # reload: true

    - name: Creating peer group
      oxlorg.opnsense.frr_bgp_peer_group:
        name: 'test2'
        as_number: 64496
        source_int: 'opt1'

    - name: Disabling peer group
      oxlorg.opnsense.frr_bgp_peer_group:
        name: 'test2'
        as_number: 64496
        source_int: 'opt1'
        enabled: false

    - name: Pulling peer groups
      oxlorg.opnsense.list:
      #  target: 'frr_bgp_peer_group'
      register: existing_entries

    - name: Printing peer groups
      ansible.builtin.debug:
        var: existing_entries.data

    - name: Removing peer group
      oxlorg.opnsense.frr_bgp_peer_group:
        name: 'test2'
        state: 'absent'
```
