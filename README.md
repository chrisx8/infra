# chrisx8/infra

This is an Ansible monorepo for my homelab Linux environment.

## Usage

### Install dependencies

Install the following packages:

- Python **3.15**
- [**actionlint**](https://github.com/rhysd/actionlint)
- [**direnv**](https://direnv.net)
- [**prek**](https://github.com/j178/prek)
- [**uv**](https://github.com/astral-sh/uv)

### Set up repo environment

Install repo dependencies, including Ansible, Ansible collections, `ansible-lint`, pre-commit hooks, and other Python packages:

```bash
./bootstrap.sh
```

After bootstrapping, set up the [direnv shell hook](https://direnv.net/docs/hook.html) and open a new terminal session
with the hook enabled. Allow the `.envrc` to automatically activate the virtualenv when entering the repo:

```bash
direnv allow
```

### Update environment

Re-running the repo setup will update Python packages and Ansible collections:

```bash
./bootstrap.sh
```

### Inventory

Ansible inventory lives in a separate repo, [chrisx8/infra-inventory](https://github.com/chrisx8/infra-inventory).
`./bootstrap.sh` clones it into `inventory/` on first run, and pulls it on subsequent runs. The `inventory/`
directory is `.gitignore`d in this repo.

### Run playbooks

From the repo root, run a playbook from `plays/`:

```bash
ansible-playbook plays/<playbook>.yml
```

| Playbook                    | Purpose                                                                      |
| --------------------------- | ---------------------------------------------------------------------------- |
| `deploy_os.yml`             | Base OS config for EL and Proxmox VE hosts                                   |
| `deploy_host_<service>.yml` | Deploy host-level service (admin, container_runtime, k3s, pihole, tailscale) |
| `deploy_network.yml`        | Configure network devices (FortiGate)                                        |
| `deploy_saas.yml`           | Configure Tailscale policy                                                   |
| `deploy_app.yml`            | Deploy Kubernetes apps                                                       |
| `decom_app.yml`             | Remove Kubernetes apps                                                       |
| `upgrade_os.yml`            | OS package upgrades                                                          |
| `validate.yml`              | Inventory validation (also runs as a pre-commit hook)                        |

### Lint

Run all pre-commit hooks, including workflow and TOML checks, Ansible linting, and inventory validation:

```bash
prek run --all-files
```

## Dependencies

Dependencies are declared in various places:

- Python dependencies are pinned by minor versions, declared in `pyproject.toml`
  - Re-run setup after updating dependency pins
- Remote pre-commit hooks are pinned by exact versions in `prek.toml`
  - Update by running `prek autoupdate`
- Ansible collections are pinned by minor versions, declared in `requirements.yml`
  - Re-run setup after updating dependency pins

## License

[GNU GPLv3](LICENSE)

Copyright (c) 2021-2026 Chris Xiao
