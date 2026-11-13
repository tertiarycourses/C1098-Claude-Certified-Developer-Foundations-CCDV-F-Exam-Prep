# Sourced by every lab's .sh script. Loads ANTHROPIC_API_KEY from labs/.env
# (or from a .env in the course folder above it) and stops with a clear message if it is missing.
_labs="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for _f in "$_labs/.env" "$_labs/../.env"; do
  if [ -z "${ANTHROPIC_API_KEY:-}" ] && [ -f "$_f" ]; then set -a; . "$_f"; set +a; fi
done
if [ -z "${ANTHROPIC_API_KEY:-}" ] || [ "${ANTHROPIC_API_KEY}" = "sk-ant-your-key-here" ]; then
  echo "ANTHROPIC_API_KEY is not set. Copy labs/.env.example to labs/.env and paste your key after the =." >&2
  exit 1
fi
MODEL="claude-haiku-5-5"   # every lab uses Claude Haiku 5.5
