#!/usr/bin/env bash
set -euo pipefail

RAIZ=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
TRABAJO="${TMPDIR:-/tmp}/acaa-sicue-medidas"
BANCO="$TRABAJO/banco"
HERRAMIENTAS="$TRABAJO/home"
PROYECTO="$TRABAJO/proyecto"
SOLO_UV="$TRABAJO/solo-uv"

INSTALAR_UV='curl -LsSf https://astral.sh/uv/0.13.15/install.sh | sh'
INSTALAR_PDM='curl -sSL https://pdm-project.org/install.sh | bash -s -- -v 2.29.8'
INSTALAR_POETRY='curl -sSL https://install.python-poetry.org | python3 - --version 2.5.3'
INSTALAR_POE='uv tool install poethepoet==0.49.0'
INSTALAR_HATCH='mkdir -p ~/.local/bin && curl -sSL https://github.com/pypa/hatch/releases/download/hatch-v1.18.2/hatch-x86_64-unknown-linux-gnu.tar.gz | tar xz -C ~/.local/bin'

medir() {
    local home=$1 path=$2
    shift 2
    env -i HOME="$home" PATH="$path" hyperfine --runs 10 "$@"
}

preparar() {
    [ -d "$PROYECTO" ] && return
    mkdir -p "$HERRAMIENTAS" "$SOLO_UV"
    for orden in "$INSTALAR_UV" "$INSTALAR_PDM" "$INSTALAR_POETRY" "$INSTALAR_HATCH"; do
        env -i HOME="$HERRAMIENTAS" PATH="$HERRAMIENTAS/.local/bin:/usr/bin:/bin" sh -c "$orden"
    done
    ln -s "$HERRAMIENTAS/.local/bin/uv" "$SOLO_UV/uv"
    env -i HOME="$HERRAMIENTAS" PATH="$HERRAMIENTAS/.local/bin:/usr/bin:/bin" sh -c "$INSTALAR_POE"

    mkdir -p "$PROYECTO"
    git -C "$RAIZ" archive HEAD | tar x -C "$PROYECTO" --exclude=uv.lock
    sed -i 's/^check = .*/check = "python3 -m compileall -q acaa_sicue"/' "$PROYECTO/pyproject.toml"
    cat >>"$PROYECTO/pyproject.toml" <<'EOF'

[tool.pdm]
distribution = false

[tool.pdm.scripts]
check = "python3 -m compileall -q acaa_sicue"

[tool.poetry]
package-mode = false

[tool.hatch.envs.default]
skip-install = true

[tool.hatch.envs.default.scripts]
check = "python3 -m compileall -q acaa_sicue"
EOF
    (
        cd "$PROYECTO"
        export HOME="$HERRAMIENTAS" PATH="$HERRAMIENTAS/.local/bin:/usr/bin:/bin"
        python3 -m venv .venv
        uv lock
        pdm lock
        poetry lock
    )
}

case "$1" in
instalacion-dependencias)
    medir "$BANCO" "$BANCO/.local/bin:/usr/bin:/bin" \
        --warmup 1 \
        --prepare "rm -rf $BANCO && mkdir -p $BANCO" \
        -n uv "$INSTALAR_UV && uv --version" \
        -n PDM "$INSTALAR_PDM && pdm --version" \
        -n Poetry "$INSTALAR_POETRY && poetry --version"
    ;;
instalacion-tareas)
    preparar
    medir "$BANCO" "$BANCO/.local/bin:$SOLO_UV:/usr/bin:/bin" \
        --warmup 1 \
        --prepare "rm -rf $BANCO && mkdir -p $BANCO" \
        -n "Poe the Poet" "$INSTALAR_POE && poe --version" \
        -n PDM "$INSTALAR_PDM && pdm --version" \
        -n Hatch "$INSTALAR_HATCH && hatch --version"
    ;;
entorno-virtual)
    preparar
    cd "$PROYECTO"
    medir "$HERRAMIENTAS" "$HERRAMIENTAS/.local/bin:/usr/bin:/bin" \
        --warmup 1 \
        --prepare "rm -rf .venv ~/.cache/uv ~/.cache/pdm ~/.cache/pypoetry" \
        -n uv "uv sync --locked" \
        -n PDM "pdm sync" \
        -n Poetry "POETRY_VIRTUALENVS_IN_PROJECT=true poetry sync"
    ;;
check)
    preparar
    cd "$PROYECTO"
    medir "$HERRAMIENTAS" "$HERRAMIENTAS/.local/bin:/usr/bin:/bin" \
        --warmup 3 \
        -n "Poe the Poet" "poe check" \
        -n PDM "pdm run check" \
        -n Hatch "hatch run check"
    ;;
esac
