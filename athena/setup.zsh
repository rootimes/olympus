#!/usr/bin/env zsh
# From the repository root: zsh athena/setup.zsh
# Check without changing files: zsh athena/setup.zsh --validate-only
# For an alternate Codex home, set ATHENA_CODEX_HOME in the environment.
set -eu

validate_only=false
case "${1:-}" in
    '') ;;
    --validate-only) validate_only=true ;;
    *) printf 'Usage: zsh athena/setup.zsh [--validate-only]\n' >&2; exit 2 ;;
esac
if [ "$#" -gt 1 ]; then
    printf 'Usage: zsh athena/setup.zsh [--validate-only]\n' >&2
    exit 2
fi

fail() { printf '%s\n' "$*" >&2; exit 1; }
present() { [ -e "$1" ] || [ -L "$1" ]; }

athena_root=$(cd -P "$(dirname "$0")" && pwd -P)
repo_root=$(dirname "$athena_root")
project_codex="$repo_root/.codex"
profile_link="$project_codex/profiles/athena"
profile_file="$athena_root/athena.config.toml"
athena_codex_home="${ATHENA_CODEX_HOME:-${CODEX_HOME:-${HOME}/.codex}}"
case "$athena_codex_home" in
    /*) ;;
    *) fail "Codex home must be an absolute path: $athena_codex_home" ;;
esac
user_profile_file="$athena_codex_home/athena.config.toml"
user_config_file="$athena_codex_home/config.toml"

athena_skills=(create-dev-ticket work-items assign-task)

skill_source() {
    case "$1" in
        create-dev-ticket) printf '%s' 'skills/actions/create-dev-ticket' ;;
        work-items) printf '%s' 'skills/flows/work-items' ;;
        assign-task) printf '%s' 'skills/actions/assign-task' ;;
        *) fail "Unknown Athena skill: $1" ;;
    esac
}

toml_quote() {
    printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g' | awk '{ printf "\"%s\"", $0 }'
}

assert_directory() {
    if present "$1"; then
        [ -d "$1" ] && [ ! -L "$1" ] || fail "Expected a regular directory: $1"
    elif [ "$validate_only" = true ]; then
        fail "Missing directory: $1"
    fi
}

assert_link() {
    link_path=$1
    expected_target=$2
    if present "$link_path"; then
        [ -L "$link_path" ] || fail "Existing path is not a symlink: $link_path"
        actual_target=$(readlink "$link_path") || fail "Cannot read symlink: $link_path"
        [ "$actual_target" = "$expected_target" ] || fail "Conflicting symlink: $link_path (expected target: $expected_target)"
    elif [ "$validate_only" = true ]; then
        fail "Missing symlink: $link_path"
    fi
}

# Return one of: missing, ok, conflict, invalid. Parse only TOML skills.config blocks.
skill_state() {
    config_path=$1
    wanted_path=$2
    wanted_enabled=$3
    if ! present "$config_path"; then
        printf '%s' missing
        return
    fi
    [ -f "$config_path" ] || fail "Expected a config file: $config_path"
    awk -v wanted="$wanted_path" -v required="$wanted_enabled" '
        function decode_basic(value,    i, ch, output) {
            output = ""
            for (i = 1; i <= length(value); i++) {
                ch = substr(value, i, 1)
                if (ch == "\\" && i < length(value)) {
                    i++
                    ch = substr(value, i, 1)
                    if (ch != "\\" && ch != "\"") output = output "\\"
                }
                output = output ch
            }
            return output
        }
        function finish_block() {
            if (!in_block) return
            if (malformed) invalid = 1
            if (block_path == wanted) {
                matches++
                if (block_enabled != required) conflict = 1
            }
        }
        /^[[:space:]]*\[\[skills\.config\]\][[:space:]]*(#.*)?$/ {
            finish_block()
            in_block = 1
            block_path = ""
            block_enabled = ""
            malformed = 0
            next
        }
        /^[[:space:]]*\[/ {
            finish_block()
            in_block = 0
            next
        }
        in_block && /^[[:space:]]*path[[:space:]]*=/ {
            value = $0
            sub(/^[[:space:]]*path[[:space:]]*=[[:space:]]*/, "", value)
            quote = substr(value, 1, 1)
            if (quote != "\"" && quote != sprintf("%c", 39)) { malformed = 1; next }
            value = substr(value, 2)
            if (!match(value, quote "[[:space:]]*(#.*)?$")) { malformed = 1; next }
            value = substr(value, 1, RSTART - 1)
            if (quote == "\"") value = decode_basic(value)
            block_path = value
            next
        }
        in_block && /^[[:space:]]*enabled[[:space:]]*=/ {
            value = $0
            sub(/^[[:space:]]*enabled[[:space:]]*=[[:space:]]*/, "", value)
            sub(/[[:space:]]*(#.*)?$/, "", value)
            if (value != "true" && value != "false") malformed = 1
            block_enabled = value
        }
        END {
            finish_block()
            if (invalid) print "invalid"
            else if (matches > 1 || conflict) print "conflict"
            else if (matches == 1) print "ok"
            else print "missing"
        }
    ' "$config_path"
}

assert_profile() {
    config_path=$1
    if ! present "$config_path"; then
        [ "$validate_only" = false ] || fail "Missing profile config: $config_path"
        return
    fi
    [ -f "$config_path" ] || fail "Expected a profile file: $config_path"
    block_count=$(awk '/^[[:space:]]*\[\[skills\.config\]\][[:space:]]*(#.*)?$/ { n++ } END { print n + 0 }' "$config_path")
    [ "$block_count" -eq "${#athena_skills[@]}" ] || fail "Profile contains unexpected skill overrides: $config_path"
    for skill in "${athena_skills[@]}"; do
        config_skill_path="$project_codex/skills/$skill/SKILL.md"
        state=$(skill_state "$config_path" "$config_skill_path" true)
        [ "$state" = ok ] || fail "Profile does not enable $config_skill_path: $config_path ($state)"
    done
}

# Check every existing path and setting before creating anything.
for directory in "$project_codex" "$project_codex/profiles" "$project_codex/skills" "$athena_codex_home"; do
    assert_directory "$directory"
done
assert_link "$profile_link" "$athena_root"
for skill in "${athena_skills[@]}"; do
    source_path="$athena_root/$(skill_source "$skill")"
    [ -f "$source_path/SKILL.md" ] || fail "Missing skill source: $source_path"
    assert_link "$project_codex/skills/$skill" "$profile_link/$(skill_source "$skill")"
done
assert_profile "$profile_file"
assert_profile "$user_profile_file"
if present "$user_config_file"; then
    [ -f "$user_config_file" ] || fail "Expected a user config file: $user_config_file"
fi

for skill in "${athena_skills[@]}"; do
    config_skill_path="$project_codex/skills/$skill/SKILL.md"
    state=$(skill_state "$user_config_file" "$config_skill_path" false)
    case "$state" in
        ok) ;;
        missing) [ "$validate_only" = false ] || fail "Missing disabled user skill setting: $config_skill_path" ;;
        *) fail "Conflicting user skill setting: $config_skill_path ($state); no files changed." ;;
    esac
done
if [ "$validate_only" = true ]; then
    printf '%s\n' 'Athena links and profile settings are valid.'
    exit 0
fi

umask 077
mkdir -p "$project_codex/profiles" "$project_codex/skills" "$athena_codex_home"
if ! present "$profile_link"; then ln -s "$athena_root" "$profile_link"; fi
for skill in "${athena_skills[@]}"; do
    link_path="$project_codex/skills/$skill"
    if ! present "$link_path"; then ln -s "$profile_link/$(skill_source "$skill")" "$link_path"; fi
done

if ! present "$profile_file" && ! present "$user_profile_file"; then
    {
        printf '%s\n' '# Generated by athena/setup.zsh for this checkout; do not commit this machine-specific file.'
        for skill in "${athena_skills[@]}"; do
            printf '\n[[skills.config]]\npath = %s\nenabled = true\n' "$(toml_quote "$project_codex/skills/$skill/SKILL.md")"
        done
    } > "$profile_file"
fi
if ! present "$profile_file"; then cp "$user_profile_file" "$profile_file"; fi
if ! present "$user_profile_file"; then ln -s "$profile_file" "$user_profile_file"; fi

need_comment=false
for skill in "${athena_skills[@]}"; do
    config_skill_path="$project_codex/skills/$skill/SKILL.md"
    state=$(skill_state "$user_config_file" "$config_skill_path" false)
    if [ "$state" = missing ]; then
        if [ "$need_comment" = false ]; then
            printf '\n# Athena skills are enabled only when --profile athena is selected.\n' >> "$user_config_file"
            need_comment=true
        fi
        printf '[[skills.config]]\npath = %s\nenabled = false\n\n' "$(toml_quote "$config_skill_path")" >> "$user_config_file"
    fi
done

printf '%s\n' 'Athena installed. Start Codex in this repository with: codex --profile athena'
