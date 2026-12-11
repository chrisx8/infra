# Ansible Role: `cx_tailscale_policy`

This role manages the complete Tailscale policy file for one tailnet per inventory host.

## Role variables

| Variable                            | Description                                        | Required |
| ----------------------------------- | -------------------------------------------------- | -------- |
| `cx_tailscale_policy_client_id`     | OAuth client ID                                    | Yes      |
| `cx_tailscale_policy_client_secret` | OAuth client secret                                | Yes      |
| `cx_tailscale_policy_config`        | Complete policy as a YAML mapping, including tests | Yes      |
| `cx_tailscale_policy_tailnet`       | Tailnet name                                       | Yes      |

Important note:

- A Tailscale OAuth client with the [required scopes](https://tailscale.com/docs/reference/trust-credentials)
  `policy_file`, `devices:posture_attributes` and `devices:core:read`. For check mode only, use
  `policy_file:read`, `devices:posture_attributes:read` and `devices:core:read`.
- Set `cx_tailscale_policy_config: {}` to leave a tailnet unmanaged. The role skips all API calls and leaves the
  existing policy untouched.

## Required facts

None.

## System requirements

This role executes on the Ansible controller and uses the Tailscale REST API. The Ansible controller host must have `json5` and `tailscale` Python packages.
