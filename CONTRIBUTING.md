# Contribute

Thank you for considering to contribute to this project!

## What to contribute

* supply PR's for [issues/features in the "backlog"](https://github.com/O-X-L/ansible-opnsense/issues?q=label%3Ano-resources%20OR%20label%3A%22help%20wanted%22)
* report errors as [issues](https://github.com/O-X-L/ansible-opnsense/issues)
* test unstable modules and [report if they work as expected](https://github.com/O-X-L/ansible-opnsense/discussions/new?category=general)
* add [ansible-based tests](https://github.com/O-X-L/ansible-opnsense/blob/latest/tests) for some error-case(s) you have encountered
* extend or correct the [documentation](https://github.com/O-X-L/ansible-opnsense/blob/latest/docs)
* add missing inline documentation [as standardized](https://docs.ansible.com/ansible/latest/dev_guide/developing_modules_documenting.html#documentation-block)
  * should be placed in `<COLLECTION>/plugins/module_utils/inline_docs/<MODULE>.py` and then imported in the module
* contribute code fixes or optimizations
* implement additional API endpoints/modules
* Please: when creating PR's make sure to keep them as small as possible (while still grouping the required changes together) - as this makes reviewing much easier & faster!

----

## LLM-supported development

If LLM-generated/-supported changes are contributed - please add this as "notice" to the PR for transparency!

You can use `scripts/dev-llm-container.sh` & corresponding `DockerfileDevLLM` which has all the required dependencies installed. It uses OpenCode which works with all the common API-providers and some local models. But you can of course also use other harnesses.

Please make sure the LLM-agent reads the `Agent.md` so it has the required context.

----

## Module development

See: [Documentation - Development](https://ansible-opnsense.oxl.app/usage/4_develop.html)

----

## Review Actions

These workflow-actions can only be triggered by project maintainers.

* Comment on PR starting with "`/review`"

  Triggers the review-bot (*currently using Deepseek as LLM*)

  Workflow: `.github/workflows/review-bot.yml`

* Comment on PR containing "`/change-summary`"

  Triggers the creation of a PR change-summary comment (*containing table that categorizes the changes for a brief/quick overview of what the PR contains*)

  Workflow: `.github/workflows/review-change-summary.yml`
