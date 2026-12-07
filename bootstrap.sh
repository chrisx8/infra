#!/usr/bin/env bash
set -e

cd -- "$(dirname -- "$0")"

if [ -z "$CI" ] && [ ! -d inventory ]; then
    echo "## Cloning inventory repo"
    git clone https://github.com/chrisx8/infra-inventory.git inventory
    echo

    echo "## Installing pre-commit hooks for inventory repo"
    pushd inventory >/dev/null || exit 1
    prek install --install-hooks --overwrite
    popd >/dev/null
    echo
elif [ -d inventory ]; then
    echo "## Pulling inventory repo"
    pushd inventory >/dev/null || exit 1
    git pull
    popd >/dev/null
    echo
fi

if [ -z "$CI" ]; then
    echo "## Installing pre-commit hooks"
    prek install --install-hooks --overwrite
    echo
fi

echo "## Building virtualenv with uv"
uv sync --upgrade
echo

echo "## Installing Ansible collections"
uv run ansible-galaxy collection install -U -r requirements.yml
echo
