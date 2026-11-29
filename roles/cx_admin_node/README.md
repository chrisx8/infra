# Ansible Role: `cx_admin_node`

This role deploys packages on Ansible infrastructure admin hosts.

Installed packages:

- Ansible environment: `direnv`
- AppImage runtime : `fuse`
- Development tools: `git-core`, `iperf3`, `make`, `mtr`, `nvim`
- Kubernetes: `helm`, `k9s`, `kubecolor`, `kubectl`
- Shell environment: `bat`, `fzf`, `gdu`, `sqlite`, `tmux`, `zsh`

## Role variables

| Variable                    | Description                                 | Required            |
| --------------------------- | ------------------------------------------- | ------------------- |
| `cx_admin_node_k8s_version` | Kubernetes version for kubectl installation | No, default `v1.37` |

## Required facts

| Fact           | Purpose                                                  |
| -------------- | -------------------------------------------------------- |
| `distribution` | Checking system requirements                             |
| `platform`     | Checking architecture and selecting binaries to download |

## System requirements

EL 9 or newer on `x86_64` or `aarch64`.
