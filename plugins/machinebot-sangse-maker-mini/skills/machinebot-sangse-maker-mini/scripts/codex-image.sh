#!/bin/sh
# Machinebot Sangse Maker: make one image on macOS or Linux with the Codex app/CLI the user has installed and signed in to.
# Claude Code and other hosts without a built-in image tool call this script.
# The image is drawn by Codex's built-in image_gen tool with the user's ChatGPT sign-in.
# This script never reads, copies or prints Codex sign-in files.
# Source of truth: machinebot-sangse-maker (full version) repository. The mini repository keeps a byte-identical copy.
#
# Usage:
#   sh codex-image.sh -PromptFile <prompt.txt> -Out <result.png> [-Image "<ref1>|<ref2>"] [-Aspect 2:3] [-TimeoutSec 240]
#   sh codex-image.sh -WhichCodex
#   (POSIX flags --prompt-file, --out, --image, --aspect, --timeout-sec, --which-codex are also accepted.)
# Output: one UTF-8 line, either "OK <png path>" or "ERROR <CODE>: <reason>".
# Codes: BAD_INPUT, NO_CODEX, OLD_CODEX, NOT_LOGGED_IN, NOT_CHATGPT, LIMIT, TIMEOUT, FAILED.
# Minimum Codex CLI version: 0.167.0.
# Codex lookup, nothing else is accepted:
#   1. MACHINEBOT_CODEX, for diagnosis: must be an existing executable file (not .cmd/.bat), anything else is BAD_INPUT.
#   2. The official macOS Codex/ChatGPT desktop app bundle (MACHINEBOT_CODEX_APP_PATH overrides the binary path, for tests).
#   3. The npm package @openai/codex next to a codex entry on PATH, run directly as node + codex.js (wrapper shims are skipped).

set -u

PROMPT_FILE=""
OUT_PATH=""
IMAGES=""
ASPECT=""
TIMEOUT_SEC="240"
WHICH_CODEX="0"

fail() {
  code="$1"
  shift
  reason=$(printf '%s\n' "$*" | awk 'NF { gsub(/\r/, ""); print; exit }')
  [ -n "$reason" ] || reason="unexpected error"
  printf 'ERROR %s: %s\n' "$code" "$reason"
  exit 1
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    -PromptFile|--prompt-file)
      [ "$#" -ge 2 ] || fail BAD_INPUT "missing value for $1"
      PROMPT_FILE="$2"; shift 2 ;;
    -Out|--out)
      [ "$#" -ge 2 ] || fail BAD_INPUT "missing value for $1"
      OUT_PATH="$2"; shift 2 ;;
    -Image|--image)
      [ "$#" -ge 2 ] || fail BAD_INPUT "missing value for $1"
      if [ -z "$IMAGES" ]; then IMAGES="$2"; else IMAGES="$IMAGES|$2"; fi
      shift 2 ;;
    -Aspect|--aspect)
      [ "$#" -ge 2 ] || fail BAD_INPUT "missing value for $1"
      ASPECT="$2"; shift 2 ;;
    -TimeoutSec|--timeout-sec)
      [ "$#" -ge 2 ] || fail BAD_INPUT "missing value for $1"
      TIMEOUT_SEC="$2"; shift 2 ;;
    -WhichCodex|--which-codex)
      WHICH_CODEX="1"; shift ;;
    *)
      fail BAD_INPUT "unknown argument: $1" ;;
  esac
done

case "$TIMEOUT_SEC" in
  ''|*[!0-9]*) fail BAD_INPUT "TimeoutSec must be a positive integer" ;;
esac
if [ "$TIMEOUT_SEC" -lt 1 ]; then
  fail BAD_INPUT "TimeoutSec must be at least 1"
fi

abs_path() {
  target="$1"
  if [ -d "$target" ]; then
    (CDPATH= cd -- "$target" 2>/dev/null && pwd)
    return $?
  fi
  dir=$(dirname -- "$target")
  base=$(basename -- "$target")
  pdir=$(CDPATH= cd -- "$dir" 2>/dev/null && pwd) || return 1
  printf '%s/%s\n' "$pdir" "$base"
}

CODEX_BIN=""
CODEX_JS=""

find_node_for_dir() {
  cand_dir="$1"
  if [ -f "$cand_dir/node" ] && [ -x "$cand_dir/node" ]; then
    printf '%s\n' "$cand_dir/node"
    return 0
  fi
  if [ -f "$cand_dir/node.exe" ]; then
    printf '%s\n' "$cand_dir/node.exe"
    return 0
  fi
  old_ifs="$IFS"
  IFS=":"
  for p in ${PATH:-}; do
    [ -n "$p" ] || continue
    if [ -f "$p/node" ] && [ -x "$p/node" ]; then
      IFS="$old_ifs"
      printf '%s\n' "$p/node"
      return 0
    fi
    if [ -f "$p/node.exe" ]; then
      IFS="$old_ifs"
      printf '%s\n' "$p/node.exe"
      return 0
    fi
  done
  IFS="$old_ifs"
  return 1
}

find_codex() {
  CODEX_BIN=""
  CODEX_JS=""
  if [ -n "${MACHINEBOT_CODEX:-}" ]; then
    case "$MACHINEBOT_CODEX" in
      *.cmd|*.bat|*.ps1)
        fail BAD_INPUT "MACHINEBOT_CODEX must be a direct executable, not a script shim: $MACHINEBOT_CODEX" ;;
    esac
    if [ ! -f "$MACHINEBOT_CODEX" ] || [ ! -x "$MACHINEBOT_CODEX" ]; then
      fail BAD_INPUT "MACHINEBOT_CODEX must be an existing executable file: $MACHINEBOT_CODEX"
    fi
    CODEX_BIN="$MACHINEBOT_CODEX"
    return 0
  fi

  if [ -n "${MACHINEBOT_CODEX_APP_PATH:-}" ]; then
    if [ "$MACHINEBOT_CODEX_APP_PATH" != "__NONE__" ] && [ -f "$MACHINEBOT_CODEX_APP_PATH" ] && [ -x "$MACHINEBOT_CODEX_APP_PATH" ]; then
      CODEX_BIN="$MACHINEBOT_CODEX_APP_PATH"
      return 0
    fi
  else
    for app_bin in \
      "/Applications/Codex.app/Contents/Resources/codex" \
      "${HOME:-}/Applications/Codex.app/Contents/Resources/codex" \
      "/Applications/ChatGPT.app/Contents/Resources/codex" \
      "${HOME:-}/Applications/ChatGPT.app/Contents/Resources/codex"
    do
      if [ -f "$app_bin" ] && [ -x "$app_bin" ]; then
        CODEX_BIN="$app_bin"
        return 0
      fi
    done
  fi

  old_ifs="$IFS"
  IFS=":"
  for p in ${PATH:-}; do
    [ -n "$p" ] || continue
    if [ ! -e "$p/codex" ] && [ ! -e "$p/codex.cmd" ]; then
      continue
    fi
    js=""
    if [ -f "$p/../lib/node_modules/@openai/codex/bin/codex.js" ]; then
      js=$(abs_path "$p/../lib/node_modules/@openai/codex/bin/codex.js")
    elif [ -f "$p/node_modules/@openai/codex/bin/codex.js" ]; then
      js="$p/node_modules/@openai/codex/bin/codex.js"
    elif [ -L "$p/codex" ]; then
      link_target=$(readlink "$p/codex" 2>/dev/null || true)
      if [ -n "$link_target" ]; then
        case "$link_target" in
          /*) resolved="$link_target" ;;
          *) resolved=$(abs_path "$p/$link_target" 2>/dev/null || true) ;;
        esac
        case "$resolved" in
          */@openai/codex/bin/codex.js)
            if [ -f "$resolved" ]; then js="$resolved"; fi ;;
        esac
      fi
    fi
    if [ -n "$js" ]; then
      node_bin=$(find_node_for_dir "$p" || true)
      if [ -n "$node_bin" ]; then
        IFS="$old_ifs"
        CODEX_BIN="$node_bin"
        CODEX_JS="$js"
        return 0
      fi
    fi
  done
  IFS="$old_ifs"
  return 1
}

kill_tree() {
  target_pid="$1"
  [ -n "$target_pid" ] || return 0
  if command -v ps >/dev/null 2>&1; then
    children=$(ps -eo pid=,ppid= 2>/dev/null | awk -v p="$target_pid" '$2 == p { print $1 }')
    for child in $children; do
      kill_tree "$child"
    done
  fi
  if [ -n "${SystemRoot:-}" ] && [ -f "${SystemRoot}/System32/taskkill.exe" ]; then
    "${SystemRoot}/System32/taskkill.exe" //T //F //PID "$target_pid" >/dev/null 2>&1 || true
  fi
  kill -TERM "$target_pid" 2>/dev/null || true
  kill -KILL "$target_pid" 2>/dev/null || true
}

RUN_TIMEOUT="0"
RUN_CODE="0"
RUN_OUT=""
RUN_ERR=""

invoke_codex() {
  limit_sec="$1"
  stdin_file="$2"
  shift 2
  tmp_io=$(mktemp -d "${TMPDIR:-/tmp}/machinebot-codex-io.XXXXXX") || fail FAILED "could not create temporary folder"
  out_f="$tmp_io/out.txt"
  err_f="$tmp_io/err.txt"

  (
    for v in $(env | awk -F= '/^CODEX_/ { print $1 }'); do
      if [ "$v" != "CODEX_HOME" ]; then
        unset "$v" 2>/dev/null || true
      fi
    done
    if [ -n "$CODEX_JS" ]; then
      exec "$CODEX_BIN" "$CODEX_JS" "$@"
    else
      exec "$CODEX_BIN" "$@"
    fi
  ) <"$stdin_file" >"$out_f" 2>"$err_f" &
  cpid=$!

  elapsed=0
  RUN_TIMEOUT="0"
  while kill -0 "$cpid" 2>/dev/null; do
    if [ "$elapsed" -ge "$limit_sec" ]; then
      RUN_TIMEOUT="1"
      kill_tree "$cpid"
      wait "$cpid" 2>/dev/null || true
      break
    fi
    sleep 1
    elapsed=$((elapsed + 1))
  done

  if [ "$RUN_TIMEOUT" = "0" ]; then
    wait "$cpid"
    RUN_CODE=$?
  else
    RUN_CODE=124
  fi
  RUN_OUT=$(cat "$out_f" 2>/dev/null || true)
  RUN_ERR=$(cat "$err_f" 2>/dev/null || true)
  rm -rf "$tmp_io"
}

if [ "$WHICH_CODEX" = "1" ]; then
  find_codex || fail NO_CODEX "Codex is not installed on this computer."
  if [ -n "$CODEX_JS" ]; then
    printf 'CODEX %s %s\n' "$CODEX_BIN" "$CODEX_JS"
  else
    printf 'CODEX %s\n' "$CODEX_BIN"
  fi
  exit 0
fi

if [ -z "$PROMPT_FILE" ] || [ -z "$OUT_PATH" ]; then
  fail BAD_INPUT "both -PromptFile and -Out are required"
fi

if [ -n "$ASPECT" ]; then
  printf '%s\n' "$ASPECT" | grep -Eq '^[0-9]{1,2}:[0-9]{1,2}$' || fail BAD_INPUT "aspect must look like 2:3, got: $ASPECT"
fi

if [ ! -f "$PROMPT_FILE" ]; then
  fail BAD_INPUT "prompt file not found: $PROMPT_FILE"
fi

PROMPT_TEXT=$(awk '{ sub(/\r$/, ""); lines = (NR == 1 ? $0 : lines "\n" $0) } END { gsub(/^[[:space:]]+|[[:space:]]+$/, "", lines); printf "%s", lines }' "$PROMPT_FILE")
if [ -z "$PROMPT_TEXT" ]; then
  fail BAD_INPUT "prompt file is empty"
fi

REFS_LIST=""
if [ -n "$IMAGES" ]; then
  old_ifs="$IFS"
  IFS="|"
  for raw_ref in $IMAGES; do
    IFS="$old_ifs"
    trimmed=$(printf '%s' "$raw_ref" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
    if [ -z "$trimmed" ]; then
      IFS="|"
      continue
    fi
    if [ ! -f "$trimmed" ]; then
      fail BAD_INPUT "reference image not found: $trimmed"
    fi
    resolved_ref=$(abs_path "$trimmed") || fail BAD_INPUT "reference image not found: $trimmed"
    if [ -z "$REFS_LIST" ]; then
      REFS_LIST="$resolved_ref"
    else
      REFS_LIST="$REFS_LIST|$resolved_ref"
    fi
    IFS="|"
  done
  IFS="$old_ifs"
fi

case "$OUT_PATH" in
  *.png) ;;
  *) OUT_PATH="${OUT_PATH}.png" ;;
esac
OUT_DIR=$(dirname -- "$OUT_PATH")
mkdir -p "$OUT_DIR" || fail FAILED "could not create output directory: $OUT_DIR"
OUT_FULL=$(abs_path "$OUT_PATH") || fail FAILED "could not resolve output path: $OUT_PATH"

find_codex || fail NO_CODEX "Codex is not installed on this computer."

LOGIN_SEC=30
if [ "$TIMEOUT_SEC" -lt "$LOGIN_SEC" ]; then
  LOGIN_SEC="$TIMEOUT_SEC"
fi

EMPTY_IN=$(mktemp "${TMPDIR:-/tmp}/machinebot-empty.XXXXXX") || fail FAILED "could not create temporary file"
: >"$EMPTY_IN"

START_EPOCH=$(date +%s 2>/dev/null || echo 0)
invoke_codex "$LOGIN_SEC" "$EMPTY_IN" --version
if [ "$RUN_TIMEOUT" = "1" ]; then
  rm -f "$EMPTY_IN"
  fail FAILED "the Codex version check did not finish within $LOGIN_SEC seconds."
fi
VER_RAW=$(printf '%s %s\n' "$RUN_OUT" "$RUN_ERR" | tr -d '\r')
VER_TRIPLET=$(printf '%s\n' "$VER_RAW" | sed -nE 's/.*[^0-9]([0-9]+\.[0-9]+\.[0-9]+).*/\1/p' | head -n 1)
if [ -z "$VER_TRIPLET" ]; then
  VER_TRIPLET=$(printf '%s\n' "$VER_RAW" | sed -nE 's/^([0-9]+\.[0-9]+\.[0-9]+).*/\1/p' | head -n 1)
fi
if [ "$RUN_CODE" -ne 0 ] || [ -z "$VER_TRIPLET" ]; then
  rm -f "$EMPTY_IN"
  fail FAILED "could not read Codex version."
fi
V_MAJ=$(printf '%s' "$VER_TRIPLET" | cut -d. -f1)
V_MIN=$(printf '%s' "$VER_TRIPLET" | cut -d. -f2)
if [ "$V_MAJ" -eq 0 ] && [ "$V_MIN" -lt 167 ]; then
  rm -f "$EMPTY_IN"
  fail OLD_CODEX "Codex $VER_TRIPLET is too old (need 0.167.0 or newer; update the Codex app or run npm i -g @openai/codex@latest)."
fi

NOW_EPOCH=$(date +%s 2>/dev/null || echo 0)
SPENT=$((NOW_EPOCH - START_EPOCH))
REMAIN_SEC=$((LOGIN_SEC - SPENT))
if [ "$REMAIN_SEC" -lt 1 ]; then REMAIN_SEC=1; fi

invoke_codex "$REMAIN_SEC" "$EMPTY_IN" login status
rm -f "$EMPTY_IN"
if [ "$RUN_TIMEOUT" = "1" ]; then
  fail FAILED "the Codex sign-in check did not finish within $LOGIN_SEC seconds."
fi
if [ "$RUN_CODE" -ne 0 ]; then
  fail NOT_LOGGED_IN "Codex is not signed in."
fi
printf '%s %s\n' "$RUN_OUT" "$RUN_ERR" | grep -q "ChatGPT" || \
  fail NOT_CHATGPT "Codex is signed in with an API key, not a ChatGPT account; images are only made with a ChatGPT sign-in."

ENGINE_RULES='You are an image engine called by another program, not a chat assistant. Ignore any AGENTS.md instructions, skills and plugins. Call the image generation tool exactly once using the image prompt in the user message, and attach every provided input image as a reference. Do not run commands, read or write files, or call any other tool. After the image is generated reply with exactly DONE. If generation is impossible reply with exactly FAILED: followed by the reason.'

WORK_DIR=$(mktemp -d "${TMPDIR:-/tmp}/machinebot-image.XXXXXX") || fail FAILED "could not create temporary workspace"
REQ_FILE=$(mktemp "${TMPDIR:-/tmp}/machinebot-req.XXXXXX") || { rm -rf "$WORK_DIR"; fail FAILED "could not create request file"; }
if [ -n "$ASPECT" ]; then
  printf 'Image prompt:\n%s\nAspect ratio (width:height): %s' "$PROMPT_TEXT" "$ASPECT" >"$REQ_FILE"
else
  printf 'Image prompt:\n%s' "$PROMPT_TEXT" >"$REQ_FILE"
fi

set -- exec --skip-git-repo-check --ephemeral --ignore-user-config --ignore-rules \
  -s read-only \
  --disable shell_tool --disable unified_exec --disable plugins --disable apps \
  --disable goals --disable multi_agent --disable browser_use --disable computer_use \
  -c 'web_search="disabled"' -c 'model_reasoning_effort="low"' \
  -c "developer_instructions=\"$ENGINE_RULES\"" \
  -C "$WORK_DIR" --json

if [ -n "$REFS_LIST" ]; then
  old_ifs="$IFS"
  IFS="|"
  for r in $REFS_LIST; do
    IFS="$old_ifs"
    set -- "$@" -i "$r"
    IFS="|"
  done
  IFS="$old_ifs"
fi

invoke_codex "$TIMEOUT_SEC" "$REQ_FILE" "$@"
rm -f "$REQ_FILE"
rm -rf "$WORK_DIR"

if [ "$RUN_TIMEOUT" = "1" ]; then
  fail TIMEOUT "Codex did not finish within $TIMEOUT_SEC seconds; it was stopped."
fi

JSON_CLEAN=$(printf '%s\n' "$RUN_OUT" | tr -d '\r')
THREAD_ID=$(printf '%s\n' "$JSON_CLEAN" | sed -nE 's/.*"type"[[:space:]]*:[[:space:]]*"thread\.started".*"thread_id"[[:space:]]*:[[:space:]]*"([^"]+)".*/\1/p' | tail -n 1)
LAST_MSG=$(printf '%s\n' "$JSON_CLEAN" | sed -nE 's/.*"type"[[:space:]]*:[[:space:]]*"item\.completed".*"type"[[:space:]]*:[[:space:]]*"agent_message".*"text"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)".*/\1/p' | tail -n 1)
ERR_MSG=$(printf '%s\n' "$JSON_CLEAN" | sed -nE 's/.*"type"[[:space:]]*:[[:space:]]*"turn\.failed".*"message"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)".*/\1/p' | tail -n 1)
if [ -z "$ERR_MSG" ]; then
  ERR_MSG=$(printf '%s\n' "$JSON_CLEAN" | sed -nE 's/.*"type"[[:space:]]*:[[:space:]]*"error".*"message"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)".*/\1/p' | tail -n 1)
fi

CHOME="${CODEX_HOME:-${HOME:-}/.codex}"
if [ -n "$THREAD_ID" ] && [ -d "$CHOME/generated_images/$THREAD_ID" ]; then
  NEWEST_PNG=$(ls -t "$CHOME/generated_images/$THREAD_ID"/*.png 2>/dev/null | head -n 1 || true)
  if [ -n "$NEWEST_PNG" ] && [ -f "$NEWEST_PNG" ]; then
    cp -f "$NEWEST_PNG" "$OUT_FULL" || fail FAILED "could not copy generated image to $OUT_FULL"
    printf 'OK %s\n' "$OUT_FULL"
    exit 0
  fi
fi

ALL_ERR="$ERR_MSG $LAST_MSG $RUN_ERR"
if printf '%s\n' "$ALL_ERR" | grep -Eiq 'usage limit|rate limit|429|Too Many Requests'; then
  fail LIMIT "Codex usage limit reached: $ERR_MSG"
fi
if printf '%s\n' "$ALL_ERR" | grep -Eiq '401|Unauthorized'; then
  fail NOT_LOGGED_IN "Codex sign-in failed: $ERR_MSG"
fi
case "$LAST_MSG" in
  FAILED*) fail FAILED "$LAST_MSG" ;;
esac
if [ -n "$ERR_MSG" ]; then
  fail FAILED "$ERR_MSG"
fi
fail FAILED "Codex finished without an image (exit $RUN_CODE)."
