#!/usr/bin/env bash
# Bottega installer (macOS / Linux / Git Bash).
#
# Usage (from a local checkout):
#   bash tools/install.sh [--target claude|agy|codex|all|auto] [--agy-mode plugin|skill] [--dry-run]
#
# Targets:
#   claude -> ~/.claude/skills/bottega  (+ ~/.claude/commands/bottega.md, btg.md)
#   codex  -> ~/.codex/skills/bottega
#   agy    -> plugin mode (default): ~/.gemini/config/plugins/bottega/skills/bottega
#                                    + generated ~/.gemini/config/plugins/bottega/plugin.json
#             skill mode:            ~/.gemini/config/skills/bottega
#   all    -> all of the above
#   auto   -> every agent whose config dir exists (default; falls back to claude)
#
# Options:
#   --dry-run          print actions without writing anything
#   --home DIR         install under DIR instead of $HOME (testing)
#   --source DIR       use DIR as the repo root instead of auto-detecting
#   --agy-mode MODE    plugin (default) or skill
#   -h, --help         show this help
set -euo pipefail
unset CDPATH

# --- product metadata ---
SKILL_NAME="bottega"
DISPLAY_NAME="Bottega"
PLUGIN_VERSION="0.3.0"
PLUGIN_DESCRIPTION="Intent-preserving delegation toolkit: dual discovery, active-tool blind audit, Protect List, and self-distilled Intent.md."
PROMPT_1="Run Bottega to derive domain standards and self-distill an Intent.md before building"
PROMPT_2="Start a Bottega workshop from my Intent.md with active-tool audit and a Protect List"
PROMPT_3="Audit this work with Bottega using blind audience and domain connoisseur lenses"
REQUIRED_SKILL_FILES=(
  "SKILL.md"
  "references/roles/enthusiast.md"
  "references/roles/guild.md"
  "references/roles/scout.md"
  "references/roles/blind_critic.md"
  "references/roles/connoisseur.md"
  "references/roles/verifier.md"
  "references/roles/protect_guard.md"
  "references/roles/role_forger.md"
)
COMMAND_FILES=("bottega.md" "btg.md")

TARGET="auto"
AGY_MODE="plugin"
DRY_RUN=0
HOME_DIR="${HOME:-}"
SOURCE=""

usage() { sed -n '2,21p' "$0" 2>/dev/null | sed 's/^# \{0,1\}//'; }
is_blank() {
  [ -z "${1//[[:space:]]/}" ]
}
# Fail loudly when a flag lacks its value, is whitespace-only, or receives another flag token.
need_value() {
  if [ "$2" -lt 2 ] || is_blank "${3:-}" || [ "${3#-}" != "$3" ]; then
    echo "error: $1 requires a value" >&2
    exit 2
  fi
}

check_eq_value() {
  if is_blank "$2" || [ "${2#-}" != "$2" ]; then
    echo "error: $1 requires a value" >&2
    exit 2
  fi
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target) need_value "$1" $# "${2:-}"; TARGET="$2"; shift 2 ;;
    --target=*) TARGET="${1#*=}"; check_eq_value "--target" "$TARGET"; shift ;;
    --agy-mode) need_value "$1" $# "${2:-}"; AGY_MODE="$2"; shift 2 ;;
    --agy-mode=*) AGY_MODE="${1#*=}"; check_eq_value "--agy-mode" "$AGY_MODE"; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    --home) need_value "$1" $# "${2:-}"; HOME_DIR="$2"; shift 2 ;;
    --home=*) HOME_DIR="${1#*=}"; check_eq_value "--home" "$HOME_DIR"; shift ;;
    --source) need_value "$1" $# "${2:-}"; SOURCE="$2"; shift 2 ;;
    --source=*) SOURCE="${1#*=}"; check_eq_value "--source" "$SOURCE"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown argument: $1" >&2; exit 2 ;;
  esac
done

case "$TARGET" in
  claude|agy|codex|all|auto) ;;
  *) echo "error: --target must be claude|agy|codex|all|auto (got '$TARGET')" >&2; exit 2 ;;
esac
case "$AGY_MODE" in
  plugin|skill) ;;
  *) echo "error: --agy-mode must be plugin|skill (got '$AGY_MODE')" >&2; exit 2 ;;
esac
if is_blank "$HOME_DIR"; then
  echo "error: HOME is not set; use --home DIR" >&2
  exit 2
fi

log() { printf '%s\n' "$*"; }

missing_source_file() {
  local dir="$1" rel cmd_name
  for rel in "${REQUIRED_SKILL_FILES[@]}"; do
    if [ ! -f "$dir/skill/$SKILL_NAME/$rel" ] || [ ! -s "$dir/skill/$SKILL_NAME/$rel" ]; then
      printf '%s\n' "$rel"
      return 0
    fi
  done
  for cmd_name in "${COMMAND_FILES[@]}"; do
    if [ ! -f "$dir/commands/$cmd_name" ] || [ ! -s "$dir/commands/$cmd_name" ]; then
      printf 'commands/%s\n' "$cmd_name"
      return 0
    fi
  done
  if [ -e "$dir/skill/$SKILL_NAME/references/master_templates.md" ]; then
    printf 'incompatible legacy layout (references/master_templates.md)\n'
    return 0
  fi
  if [ ! -f "$dir/LICENSE" ] || [ ! -s "$dir/LICENSE" ]; then
    printf 'LICENSE\n'
    return 0
  fi
  return 1
}

is_complete_source() {
  local rel cmd_name
  for rel in "${REQUIRED_SKILL_FILES[@]}"; do
    { [ -f "$1/skill/$SKILL_NAME/$rel" ] && [ -s "$1/skill/$SKILL_NAME/$rel" ]; } || return 1
  done
  for cmd_name in "${COMMAND_FILES[@]}"; do
    { [ -f "$1/commands/$cmd_name" ] && [ -s "$1/commands/$cmd_name" ]; } || return 1
  done
  [ ! -e "$1/skill/$SKILL_NAME/references/master_templates.md" ] || return 1
  { [ -f "$1/LICENSE" ] && [ -s "$1/LICENSE" ]; } || return 1
  return 0
}

case "$(uname -s 2>/dev/null || true)" in
  MINGW*|MSYS*|CYGWIN*) IS_CASE_INSENSITIVE=1 ;;
  *) IS_CASE_INSENSITIVE=0 ;;
esac

normalize_cmp() {
  if [ "$IS_CASE_INSENSITIVE" -eq 1 ]; then
    printf '%s' "$1" | tr '[:upper:]' '[:lower:]'
  else
    printf '%s' "$1"
  fi
}

path_dirname() {
  local p="$1"
  while [ "$p" != "/" ] && [ "${p%/}" != "$p" ]; do p="${p%/}"; done
  case "$p" in
    /) printf '/\n' ;;
    */*) p="${p%/*}"; printf '%s\n' "${p:-/}" ;;
    *) printf '.\n' ;;
  esac
}

resolve_canonical() {
  # Resolve symlinks and junctions on both the target path and existing parent ancestors.
  local p="$1" hops="${2:-0}"
  [ "$hops" -lt 40 ] || { echo "error: cyclic symlink path: $p" >&2; exit 1; }
  while [ "$p" != "/" ] && [ "${p%/}" != "$p" ]; do p="${p%/}"; done
  if [ -d "$p" ]; then
    (cd -P -- "$p" && pwd -P)
    return 0
  fi
  if [ -L "$p" ]; then
    local target
    target="$(readlink -- "$p" 2>/dev/null || true)"
    if [ -n "$target" ]; then
      case "$target" in
        /*) resolve_canonical "$target" $((hops + 1)); return $? ;;
        *) resolve_canonical "$(path_dirname "$p")/$target" $((hops + 1)); return $? ;;
      esac
    fi
  fi
  local cur="$p" tail="" parent base
  while [ ! -d "$cur" ]; do
    case "$cur" in
      /) break ;;
      */*) parent="${cur%/*}"; [ -n "$parent" ] || parent="/"; base="${cur##*/}" ;;
      *) parent="."; base="$cur" ;;
    esac
    [ "$parent" != "$cur" ] || break
    tail="/$base$tail"
    cur="$parent"
  done
  local resolved_dir
  resolved_dir="$(cd -P -- "$cur" && pwd -P)"
  # Collapse . and .. segments inside the non-existent tail.
  local result="$resolved_dir" seg rest="${tail#/}"
  while [ -n "$rest" ]; do
    case "$rest" in
      */*) seg="${rest%%/*}"; rest="${rest#*/}" ;;
      *) seg="$rest"; rest="" ;;
    esac
    case "$seg" in
      ""|".") ;;
      "..")
        if [ "$result" != "/" ]; then
          result="${result%/*}"
          [ -n "$result" ] || result="/"
        fi ;;
      *)
        if [ "$result" = "/" ]; then result="/$seg"; else result="$result/$seg"; fi ;;
    esac
  done
  printf '%s\n' "$result"
}

paths_overlap_cmp() {
  local a="$1" b="$2"
  [ "$a" != "/" ] && a="${a%/}"
  [ "$b" != "/" ] && b="${b%/}"
  if [ "$a" = "$b" ] || [ "$a" = "/" ] || [ "$b" = "/" ]; then
    return 0
  fi
  case "$a" in
    "$b"/*) return 0 ;;
  esac
  case "$b" in
    "$a"/*) return 0 ;;
  esac
  return 1
}

assert_parent_not_file() {
  local cur="$1" parent
  while [ "$cur" != "/" ] && [ "${cur%/}" != "$cur" ]; do cur="${cur%/}"; done
  case "$cur" in
    /) return 0 ;;
    */*) cur="${cur%/*}"; [ -n "$cur" ] || cur="/" ;;
    *) return 0 ;;
  esac
  while [ -n "$cur" ] && [ "$cur" != "/" ] && [ "$cur" != "." ]; do
    if [ -e "$cur" ] || [ -L "$cur" ]; then
      if [ ! -d "$cur" ]; then
        echo "error: refusing to overwrite non-directory ancestor: $cur" >&2
        exit 1
      fi
      break
    fi
    case "$cur" in
      */*) parent="${cur%/*}"; [ -n "$parent" ] || parent="/" ;;
      *) parent="." ;;
    esac
    [ "$parent" != "$cur" ] || break
    cur="$parent"
  done
}

assert_safe_skill_dest() {
  local dest="$1" dest_real dest_cmp
  [ "$SKILL_NAME" = "bottega" ] || { echo "error: refusing to modify: unexpected SKILL_NAME '$SKILL_NAME'" >&2; exit 1; }
  case "$dest" in
    */"$SKILL_NAME") ;;
    *) echo "error: refusing to modify unexpected path: $dest" >&2; exit 1 ;;
  esac
  if [ -e "$dest" ]; then
    if [ "$dest" -ef "$SOURCE" ] || [ "$dest" -ef "$SOURCE/skill/$SKILL_NAME" ]; then
      echo "error: refusing to modify destination overlapping source checkout: $dest" >&2
      exit 1
    fi
  fi
  dest_real="$(resolve_canonical "$dest")"
  dest_cmp="$(normalize_cmp "$dest_real")"
  if paths_overlap_cmp "$dest_cmp" "$SOURCE_REAL_CMP" || paths_overlap_cmp "$dest_cmp" "$SOURCE_SKILL_REAL_CMP"; then
    echo "error: refusing to modify destination overlapping source checkout: $dest" >&2
    exit 1
  fi
  assert_parent_not_file "$dest"
  if [ -e "$dest" ] && [ ! -d "$dest" ] && [ ! -L "$dest" ]; then
    echo "error: refusing to overwrite non-directory path: $dest" >&2
    exit 1
  fi
}

remove_tree() {
  local path="$1"
  if [ -L "$path" ]; then
    # Symlink: remove the link only, never the link target's contents.
    rm -f "$path"
  elif [ -e "$path" ]; then
    chmod -R u+w "$path" 2>/dev/null || true
    rm -rf "$path"
  fi
}

stage_copy_skill() {
  local dest_stage="$1" rel src dst dst_dir
  mkdir -p "$dest_stage" || return 1
  for rel in "${REQUIRED_SKILL_FILES[@]}"; do
    src="$SOURCE/skill/$SKILL_NAME/$rel"
    { [ -f "$src" ] && [ -s "$src" ]; } || { echo "error: missing or empty required skill file: $src" >&2; return 1; }
    dst="$dest_stage/$rel"
    dst_dir="$(path_dirname "$dst")" || return 1
    mkdir -p "$dst_dir" || return 1
    cp -f "$src" "$dst" || return 1
    chmod u+w "$dst" || return 1
  done
  { [ -f "$SOURCE/LICENSE" ] && [ -s "$SOURCE/LICENSE" ]; } || { echo "error: missing or empty required LICENSE file: $SOURCE/LICENSE" >&2; return 1; }
  cp -f "$SOURCE/LICENSE" "$dest_stage/LICENSE" || return 1
  chmod u+w "$dest_stage/LICENSE" || return 1
  chmod -R u+w "$dest_stage" || return 1
}

swap_staged_dir() {
  local stage="$1" dest="$2" backup="${1}.old" moved_old=0
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if ! mv "$dest" "$backup"; then
      remove_tree "$stage"
      echo "error: failed to back up existing destination: $dest" >&2
      exit 1
    fi
    moved_old=1
  fi
  if ! mv "$stage" "$dest"; then
    if [ "$moved_old" -eq 1 ]; then
      mv "$backup" "$dest" 2>/dev/null || true
    fi
    remove_tree "$stage"
    echo "error: failed to move staged install into place: $dest" >&2
    exit 1
  fi
  if [ "$moved_old" -eq 1 ]; then
    remove_tree "$backup"
  fi
}

install_skill_dir() {  # $1 label, $2 dest
  local label="$1" dest="$2" parent stage
  log "[$label] skill -> $dest"
  if [ "$DRY_RUN" -eq 1 ]; then
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      log "[dry-run] would replace existing $dest"
    fi
    log "[dry-run] would copy manifest skill files + LICENSE from $SOURCE -> $dest"
    return
  fi
  assert_safe_skill_dest "$dest"
  parent="$(path_dirname "$dest")"
  mkdir -p "$parent"
  stage="$(mktemp -d "$parent/.$SKILL_NAME.stage.XXXXXX")"
  if ! stage_copy_skill "$stage"; then
    remove_tree "$stage"
    exit 1
  fi
  swap_staged_dir "$stage" "$dest"
}

install_command_file() {  # $1 cmd_src, $2 cmd_dest
  local cmd_src="$1" cmd_dest="$2" cmd_dir cmd_name stage backup moved_old=0
  cmd_dir="$(path_dirname "$cmd_dest")"
  cmd_name="${cmd_dest##*/}"
  mkdir -p "$cmd_dir"
  stage="$(mktemp "$cmd_dir/.$cmd_name.stage.XXXXXX")"
  backup="${stage}.old"
  if ! cp -f "$cmd_src" "$stage" || ! chmod u+w "$stage"; then
    rm -f "$stage" 2>/dev/null || true
    exit 1
  fi
  if [ -L "$cmd_dest" ] || [ -e "$cmd_dest" ]; then
    if [ -d "$cmd_dest" ] && [ ! -L "$cmd_dest" ]; then
      rm -f "$stage" 2>/dev/null || true
      echo "error: refusing to overwrite directory: $cmd_dest" >&2
      exit 1
    fi
    if [ ! -L "$cmd_dest" ]; then chmod u+w "$cmd_dest" 2>/dev/null || true; fi
    if ! mv "$cmd_dest" "$backup"; then
      rm -f "$stage" 2>/dev/null || true
      exit 1
    fi
    moved_old=1
  fi
  if ! mv "$stage" "$cmd_dest"; then
    if [ "$moved_old" -eq 1 ]; then mv "$backup" "$cmd_dest" 2>/dev/null || true; fi
    rm -f "$stage" 2>/dev/null || true
    exit 1
  fi
  if [ "$moved_old" -eq 1 ]; then
    rm -f "$backup" 2>/dev/null || true
  fi
}

plugin_json() {
  cat <<EOF
{
  "name": "$SKILL_NAME",
  "displayName": "$DISPLAY_NAME",
  "version": "$PLUGIN_VERSION",
  "description": "$PLUGIN_DESCRIPTION",
  "suggestedPrompts": [
    "$PROMPT_1",
    "$PROMPT_2",
    "$PROMPT_3"
  ]
}
EOF
}

validate_all_targets() {
  local t cmd_dir cmd_name cmd_src cmd_dest cmd_dest_cmp cmd_src_cmp plugin_root
  for t in $TARGETS; do
    case "$t" in
      claude)
        assert_safe_skill_dest "$HOME_DIR/.claude/skills/$SKILL_NAME"
        cmd_dir="$HOME_DIR/.claude/commands"
        assert_parent_not_file "$cmd_dir"
        if { [ -e "$cmd_dir" ] || [ -L "$cmd_dir" ]; } && [ ! -d "$cmd_dir" ]; then
          echo "error: refusing to overwrite non-directory path: $cmd_dir" >&2
          exit 1
        fi
        for cmd_name in "${COMMAND_FILES[@]}"; do
          cmd_src="$SOURCE/commands/$cmd_name"
          if [ ! -f "$cmd_src" ] || [ ! -s "$cmd_src" ]; then
            echo "error: missing or empty required command file: $cmd_src" >&2
            exit 1
          fi
          cmd_dest="$cmd_dir/$cmd_name"
          if [ -d "$cmd_dest" ]; then
            echo "error: refusing to overwrite directory: $cmd_dest" >&2
            exit 1
          fi
          if [ -e "$cmd_dest" ] && [ "$cmd_dest" -ef "$cmd_src" ]; then
            echo "error: refusing to overwrite source command file in place: $cmd_dest" >&2
            exit 1
          fi
          cmd_dest_cmp="$(normalize_cmp "$(resolve_canonical "$cmd_dest")")"
          cmd_src_cmp="$(normalize_cmp "$(resolve_canonical "$cmd_src")")"
          if [ "$cmd_dest_cmp" = "$cmd_src_cmp" ]; then
            echo "error: refusing to overwrite source command file in place: $cmd_dest" >&2
            exit 1
          fi
          if paths_overlap_cmp "$cmd_dest_cmp" "$SOURCE_REAL_CMP" || paths_overlap_cmp "$cmd_dest_cmp" "$SOURCE_SKILL_REAL_CMP"; then
            echo "error: refusing to modify destination overlapping source checkout: $cmd_dest" >&2
            exit 1
          fi
          if [ -f "$cmd_dest" ]; then
            if ! grep -qi "bottega" "$cmd_dest"; then
              echo "error: Refusing to overwrite unrelated command file: $cmd_dest" >&2
              exit 1
            fi
          fi
        done ;;
      codex)
        assert_safe_skill_dest "$HOME_DIR/.codex/skills/$SKILL_NAME" ;;
      agy)
        if [ "$AGY_MODE" = "skill" ]; then
          assert_safe_skill_dest "$HOME_DIR/.gemini/config/skills/$SKILL_NAME"
        else
          plugin_root="$HOME_DIR/.gemini/config/plugins/$SKILL_NAME"
          assert_safe_skill_dest "$plugin_root"
          assert_safe_skill_dest "$plugin_root/skills/$SKILL_NAME"
        fi ;;
    esac
  done
}

# --- locate source (local checkout only) -------------------------------------
if [ -z "$SOURCE" ]; then
  SCRIPT_PATH="${BASH_SOURCE[0]:-}"
  if [ -n "$SCRIPT_PATH" ] && [ -f "$SCRIPT_PATH" ]; then
    SCRIPT_DIR="$(cd -P -- "$(dirname -- "$SCRIPT_PATH")" && pwd -P)"
    for cand in "$SCRIPT_DIR" "$SCRIPT_DIR/.."; do
      if is_complete_source "$cand"; then SOURCE="$(cd -P -- "$cand" && pwd -P)"; break; fi
    done
  fi
  if [ -z "$SOURCE" ]; then
    echo "error: local $DISPLAY_NAME checkout not found (expected skill/$SKILL_NAME/SKILL.md, all role cards, commands/bottega.md, commands/btg.md, and LICENSE next to or above this script)." >&2
    echo "       Clone https://github.com/Excelsus4/bottega and run tools/install.sh from the checkout, or pass --source <repo root>." >&2
    exit 1
  fi
elif ! is_complete_source "$SOURCE"; then
  missing_file="$(missing_source_file "$SOURCE" || true)"
  echo "error: $SOURCE/skill/$SKILL_NAME/SKILL.md not found or incomplete (missing ${missing_file:-SKILL.md}); pass --source <repo root> of a $DISPLAY_NAME checkout" >&2
  exit 1
else
  SOURCE="$(cd -P -- "$SOURCE" && pwd -P)"
fi
SOURCE_REAL="$(resolve_canonical "$SOURCE")"
SOURCE_SKILL_REAL="$(resolve_canonical "$SOURCE/skill/$SKILL_NAME")"
SOURCE_REAL_CMP="$(normalize_cmp "$SOURCE_REAL")"
SOURCE_SKILL_REAL_CMP="$(normalize_cmp "$SOURCE_SKILL_REAL")"
log "Source: $SOURCE"

# --- resolve targets ---------------------------------------------------------
TARGETS=""
case "$TARGET" in
  all) TARGETS="claude agy codex" ;;
  auto)
    if [ -d "$HOME_DIR/.claude" ]; then TARGETS="$TARGETS claude"; fi
    if [ -d "$HOME_DIR/.gemini" ]; then TARGETS="$TARGETS agy"; fi
    if [ -d "$HOME_DIR/.codex" ]; then TARGETS="$TARGETS codex"; fi
    if [ -z "$TARGETS" ]; then log "No agent config dirs detected; defaulting to claude"; TARGETS="claude"; fi ;;
  *) TARGETS="$TARGET" ;;
esac
TARGETS="${TARGETS# }"

# Validate all targets upfront before mutating any destination.
validate_all_targets

for t in $TARGETS; do
  case "$t" in
    claude)
      install_skill_dir claude "$HOME_DIR/.claude/skills/$SKILL_NAME"
      cmd_dir="$HOME_DIR/.claude/commands"
      for cmd_name in "${COMMAND_FILES[@]}"; do
        cmd_src="$SOURCE/commands/$cmd_name"
        if [ ! -f "$cmd_src" ] || [ ! -s "$cmd_src" ]; then
          echo "error: missing or empty required command file: $cmd_src" >&2
          exit 1
        fi
        cmd_dest="$cmd_dir/$cmd_name"
        log "[claude] command -> $cmd_dest"
        if [ "$DRY_RUN" -eq 1 ]; then
          log "[dry-run] would copy $cmd_src -> $cmd_dest"
        else
          install_command_file "$cmd_src" "$cmd_dest"
        fi
      done ;;
    codex)
      install_skill_dir codex "$HOME_DIR/.codex/skills/$SKILL_NAME" ;;
    agy)
      plugin_root="$HOME_DIR/.gemini/config/plugins/$SKILL_NAME"
      skill_mode_dir="$HOME_DIR/.gemini/config/skills/$SKILL_NAME"
      if [ "$AGY_MODE" = "skill" ]; then
        if [ -e "$plugin_root" ] || [ -L "$plugin_root" ]; then
          log "[agy] warning: plugin-mode install also exists at $plugin_root (remove it to avoid a duplicate skill)"
        fi
        install_skill_dir agy "$skill_mode_dir"
      else
        if [ -e "$skill_mode_dir" ] || [ -L "$skill_mode_dir" ]; then
          log "[agy] warning: skill-mode install also exists at $skill_mode_dir (remove it to avoid a duplicate skill)"
        fi
        log "[agy] plugin -> $plugin_root"
        manifest="$plugin_root/plugin.json"
        if [ "$DRY_RUN" -eq 1 ]; then
          if [ -e "$plugin_root" ] || [ -L "$plugin_root" ]; then
            log "[dry-run] would replace existing $plugin_root"
          fi
          log "[agy] skill -> $plugin_root/skills/$SKILL_NAME"
          log "[dry-run] would copy manifest skill files + LICENSE from $SOURCE -> $plugin_root/skills/$SKILL_NAME"
          log "[agy] manifest -> $manifest"
          log "[dry-run] would write $manifest :"
          plugin_json
        else
          assert_safe_skill_dest "$plugin_root"
          plugin_parent="$(path_dirname "$plugin_root")"
          mkdir -p "$plugin_parent"
          stage="$(mktemp -d "$plugin_parent/.$SKILL_NAME.stage.XXXXXX")"
          log "[agy] skill -> $plugin_root/skills/$SKILL_NAME"
          if ! stage_copy_skill "$stage/skills/$SKILL_NAME"; then
            remove_tree "$stage"
            exit 1
          fi
          log "[agy] manifest -> $manifest"
          if ! plugin_json > "$stage/plugin.json"; then
            remove_tree "$stage"
            exit 1
          fi
          swap_staged_dir "$stage" "$plugin_root"
        fi
      fi ;;
  esac
done

if [ "$DRY_RUN" -eq 1 ]; then
  log "Dry run complete. No files were changed."
else
  log "$DISPLAY_NAME installed for: $TARGETS"
  has_claude=0; has_agy=0; has_codex=0
  for t in $TARGETS; do
    case "$t" in
      claude) has_claude=1 ;;
      agy) has_agy=1 ;;
      codex) has_codex=1 ;;
    esac
  done
  if [ "$has_codex" -eq 1 ] && [ "$has_claude" -eq 0 ] && [ "$has_agy" -eq 0 ]; then
    log "Start a new Codex CLI session and invoke the $SKILL_NAME skill."
  elif [ "$has_claude" -eq 1 ] && [ "$has_codex" -eq 1 ]; then
    log "Start a new agent session and run /$SKILL_NAME (or /btg in Claude Code), or invoke the $SKILL_NAME skill in Codex CLI."
  elif [ "$has_claude" -eq 1 ]; then
    log "Start a new agent session and run /$SKILL_NAME (or /btg in Claude Code)."
  elif [ "$has_codex" -eq 1 ]; then
    log "Start a new agent session and run /$SKILL_NAME (or invoke the $SKILL_NAME skill in Codex CLI)."
  else
    log "Start a new agent session and run /$SKILL_NAME."
  fi
fi
