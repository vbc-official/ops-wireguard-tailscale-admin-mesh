#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="443"
SKILL_SLUG="ops-wireguard-tailscale-admin-mesh"
REPO_URL="https://github.com/vbc-official/ops-wireguard-tailscale-admin-mesh.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Danh sách máy chủ & thiết bị quản trị" "Các VPS cần tham gia mạng mesh và thiết bị (laptop) của kỹ sư vận hành."
  printf '  - %s: %s\n' "Giải pháp lựa chọn" "Tailscale (dễ triển khai, tích hợp SSO/ACL, hỗ trợ Tailscale SSH) hoặc WireGuard thuần (tự quản lý key)."
  printf '  - %s: %s\n' "Các cổng quản trị cần đưa vào VPN" "SSH (22), Grafana (3000), Prometheus (9090), Database (5432) nếu cần kết nối từ máy dev."
  printf '  - %s: %s\n' "Kênh cứu hộ dự phòng" "Xác nhận có VNC/Serial Console trên trang quản trị Cloud phòng trường hợp mất kết nối VPN."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Mạng mesh Tailscale hoặc WireGuard hoạt động ổn định trên toàn bộ VPS và máy kỹ sư."
  printf '%s\n' "2. [ ] Chính sách ACL phân quyền rõ ràng theo nhóm người dùng và nhóm máy chủ."
  printf '%s\n' "3. [ ] UFW/Cloud Firewall chỉ mở 80/443 ra Public Internet; cổng 22 và cổng quản trị chỉ nhận kết nối qua interface VPN."
  printf '%s\n' "4. [ ] Đã kiểm chứng truy cập cứu hộ qua Cloud VNC Console và thử quét cổng Public từ bên ngoài."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
