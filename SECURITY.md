# Security policy

## Report a vulnerability

Use GitHub's private
[Report a vulnerability](https://github.com/pixiebrix/agent-browser-shield/security/advisories/new)
form, or email <security@pixiebrix.com>. Please don't open a public issue, pull
request, or discussion.

Include what you can of the following:

- What an attacker could do.
- Steps to reproduce the problem, or a page that shows it.
- The extension version and the browser version.

Use test data only. Don't include real personal information, passwords, or API
keys.

## What counts as a security problem

The extension runs in your browser. It has no server, and it isn't a library, so
few problems are security problems. Report a problem privately if it lets
someone:

- Use the extension's browser access, for example to run code on other sites.
- Read the OpenAI API key that you can save in the extension's options.
- Change what we release, for example through the build process.

For everything else,
[open an issue](https://github.com/pixiebrix/agent-browser-shield/issues/new/choose).
That includes threats that a rule misses, content that a rule changes by
mistake, ideas for better rules, and ordinary bugs.

## Supported versions

We fix security problems in the
[latest release](https://github.com/pixiebrix/agent-browser-shield/releases/latest).
Earlier versions don't get separate fixes.
