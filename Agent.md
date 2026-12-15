# Development LLM-Agent Infos

## Summary

This repository contains an Ansible-Collection of modules that are used to manage services/config of OPNsense firewalls.

If LLM-generated/-supported changes are contributed - please add this as "notice" to the PR for transparency!

## Structure

* Module Entrypoints: `plugins/modules/`
* Module Logic: `plugins/module_utils/main/`
* Base Logic shared by (almost) all modules: `plugins/module_utils/base/`
* Unit-tests: `plugins/module_utils/test/` & `**_pytest.py`
* Functional/Integration tests: `tests/`
* Public Documentation: `docs/source/`

## Guideline

* Make sure to follow the existing code-style
* Always run unit-tests & linters after making changes (like seen in the github-workflows)
* Make sure to follow the development-guide: `docs/source/usage/4_develop.rst`
* Ensure API-changes match the server-side OPNsense schema:
  * See: https://docs.opnsense.org/development/api.html
  * See: https://github.com/opnsense/core/tree/master/src/opnsense/mvc/app/models/OPNsense/
* Ensure to inform the user about which OPNsense version is compatible with the current API-changes

  This information should also be contained in the PR!

  (*we have to keep compatibility in mind as these modules currently only support one version at a time*)

* Where practical at all we should add more unit-tests and functional-/integration-test-cases
* Do keep inline-comments minimal (if required at all)
* After making changes to modules or their functional-tests - the tests should be run against a Test-instance (OPNsense firewall).

  If you do not have access to run `scripts/test_single.sh` - please inform the user that he/she should run these tests for the affected modules.

* Please: when creating PR's make sure to keep them as small as possible (while still grouping the required changes together) - as this makes reviewing much easier & faster!
