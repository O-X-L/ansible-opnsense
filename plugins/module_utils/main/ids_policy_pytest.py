from ansible_collections.oxlorg.opnsense.plugins.module_utils.main.ids_policy import Policy


def _policy(ruleset_names: dict) -> Policy:
    p = Policy.__new__(Policy)
    p.ruleset_names = ruleset_names
    return p


def test_policy_format_ruleset():
    p = _policy({'abuse.ch.feodotracker.rules': 'abuse.ch.feodotracker'})
    rulesets = {'uuid-1': {'value': 'abuse.ch.feodotracker.rules'}}

    assert p._format_ruleset(rulesets) == {'abuse.ch.feodotracker': 'uuid-1'}


def test_policy_format_ruleset_skips_removed_ruleset():
    # a ruleset that was removed from OPNsense stays in the config and is listed by the policy API
    p = _policy({'abuse.ch.feodotracker.rules': 'abuse.ch.feodotracker'})
    rulesets = {
        'uuid-1': {'value': 'abuse.ch.feodotracker.rules'},
        'uuid-2': {'value': 'abuse.ch.sslipblacklist.rules'},
    }

    assert p._format_ruleset(rulesets) == {'abuse.ch.feodotracker': 'uuid-1'}
