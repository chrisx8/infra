#!/usr/bin/python
"""Manage a complete Tailscale policy file."""

DOCUMENTATION = r"""
---
module: tailscale_policy
short_description: Manage Tailscale ACL policy
description:
  - Validate a complete policy and its embedded tests before replacing the current policy.
  - Check mode validates without writing. Diff mode exposes policy contents.
author: Chris Xiao (@chrisx8)
requirements:
  - tailscale
  - json5
options:
  client_id:
    description: OAuth client ID.
    type: str
    required: true
  client_secret:
    description: OAuth client secret.
    type: str
    required: true
  policy:
    description: Complete nonempty policy mapping.
    type: dict
    required: true
  tailnet:
    description: Tailnet name.
    type: str
    required: true
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
"""

EXAMPLES = r"""
- name: Manage a tailnet policy
  tailscale_policy:
    tailnet: example.com
    client_id: "{{ oauth_id }}"
    client_secret: "{{ oauth_secret }}"
    policy:
      grants:
        - src: ["group:ops"]
          dst: ["tag:server"]
          ip: ["tcp:22"]
      groups:
        group:ops: ["admin@example.com"]
      tagOwners:
        tag:server: ["group:ops"]
"""

RETURN = r"""
changed:
  description: Whether the policy differs from the requested mapping.
  returned: success
  type: bool
diff:
  description: Current and desired policies in the before and after fields, excluding comments and formatting.
  returned: when changed and diff mode is enabled
  type: dict
msg:
  description: Policy outcome or failure reason.
  returned: on failure or with C(-v) or higher
  type: str
"""

import asyncio
import json

import json5
from ansible.module_utils.basic import AnsibleModule
from tailscale import (
    Tailscale,
    TailscaleAuthenticationError,
    TailscaleError,
    TailscaleResponseError,
)


async def configure(module):
    params = module.params
    desired = params["policy"]
    if not desired:
        raise ValueError("Refusing to manage an empty policy.")
    proposed = json.dumps(desired, indent=2, allow_nan=False) + "\n"

    async with Tailscale(
        tailnet=params["tailnet"],
        oauth_client_id=params["client_id"],
        oauth_client_secret=params["client_secret"],
    ) as client:
        current = await client.policy_file()
        try:
            existing = json5.loads(current.policy)
        except ValueError as exc:
            raise ValueError(f"Cannot parse current Tailscale policy: {exc}") from exc
        if not isinstance(existing, dict):
            raise TypeError("Expected the current Tailscale policy to be an object.")

        validation = await client.validate_policy_file(proposed)
        for test in validation.data:
            for warning in test.warnings:
                module.warn(f"Tailscale policy test for {test.user}: {warning}")
        errors = [
            f"{test.user}: {error}" for test in validation.data for error in test.errors
        ]
        if not validation.valid or errors:
            details = [validation.message or "Embedded policy tests failed", *errors]
            raise ValueError(
                "Tailscale policy validation failed: " + "\n".join(details)
            )

        result = {"changed": False}
        if json.dumps(existing, sort_keys=True) == json.dumps(desired, sort_keys=True):
            if module._verbosity >= 1:
                result["msg"] = "Policy already up to date. Skipped update."
            return result
        if not current.etag or current.etag.strip() in ("", "*"):
            raise ValueError(
                "Missing or unsafe policy ETag. Refusing an unconditional update."
            )

        result = {"changed": True}
        if module._diff:
            result["diff"] = {"before": existing, "after": desired}
        if module.check_mode:
            if module._verbosity >= 1:
                result["msg"] = "Policy would be updated. Skipped write in check mode."
        else:
            await client.set_policy_file(proposed, etag=current.etag)
            if module._verbosity >= 1:
                result["msg"] = "Policy updated."
        return result


def main():
    module = AnsibleModule(
        argument_spec={
            "client_id": {"type": "str", "required": True, "no_log": True},
            "client_secret": {"type": "str", "required": True, "no_log": True},
            "policy": {"type": "dict", "required": True},
            "tailnet": {"type": "str", "required": True},
        },
        supports_check_mode=True,
    )
    try:
        result = asyncio.run(configure(module))
    except TailscaleAuthenticationError:
        module.fail_json(
            msg="Tailscale authorization failed. Check OAuth credentials and policy_file scopes."
        )
    except TailscaleResponseError as exc:
        if exc.status in (409, 412):
            module.fail_json(
                msg="Tailscale policy changed concurrently. Review the diff and retry."
            )
        else:
            module.fail_json(
                msg=f"Tailscale API returned HTTP {exc.status}: {exc.reason}"
            )
    except (TailscaleError, ValueError) as exc:
        module.fail_json(msg=str(exc))
    else:
        module.exit_json(**result)


if __name__ == "__main__":
    main()
