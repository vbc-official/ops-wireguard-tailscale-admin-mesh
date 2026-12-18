#!/usr/bin/env python3
"""Python runner and input validator for ops-wireguard-tailscale-admin-mesh."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "443",
  "slug": "ops-wireguard-tailscale-admin-mesh",
  "title": "Thiết lập mạng riêng ảo WireGuard / Tailscale bảo vệ cổng quản trị nội bộ",
  "description": "Xây dựng lớp mạng riêng ảo (Zero-Trust Admin Mesh) bằng Tailscale hoặc WireGuard để đóng hoàn toàn các cổng quản trị nhạy cảm (SSH 22, PostgreSQL 5432, Redis 6379, Grafana 3000, Portainer) khỏi Internet công khai.",
  "category": "Hạ tầng Cloud, VPS, DevOps & SecOps",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Danh sách máy chủ & thiết bị quản trị",
      "detail": "Các VPS cần tham gia mạng mesh và thiết bị (laptop) của kỹ sư vận hành."
    },
    {
      "field": "Giải pháp lựa chọn",
      "detail": "Tailscale (dễ triển khai, tích hợp SSO/ACL, hỗ trợ Tailscale SSH) hoặc WireGuard thuần (tự quản lý key)."
    },
    {
      "field": "Các cổng quản trị cần đưa vào VPN",
      "detail": "SSH (22), Grafana (3000), Prometheus (9090), Database (5432) nếu cần kết nối từ máy dev."
    },
    {
      "field": "Kênh cứu hộ dự phòng",
      "detail": "Xác nhận có VNC/Serial Console trên trang quản trị Cloud phòng trường hợp mất kết nối VPN."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Cài đặt Tailscale hoặc WireGuard trên các VPS",
      "actions": [
        "Với Tailscale: cài đặt tailscale trên từng VPS, chạy tailscale up (khuyến nghị gắn tag như tag:prod-vps và tắt key expiry cho server).",
        "Với WireGuard: tạo cặp khóa Private/Public trên mỗi node, cấu hình /etc/wireguard/wg0.conf với dải IP riêng (ví dụ 10.66.0.0/24) và bật systemctl enable --now wg-quick@wg0."
      ]
    },
    {
      "stepTitle": "Thiết lập Access Control List (ACL) theo vai trò",
      "actions": [
        "Trên Tailscale ACL (hoặc firewall trên giao diện wg0), chỉ cho phép nhóm admin/devops truy cập vào cổng 22 của tag:prod-vps.",
        "Chặn các thiết bị nhân sự thông thường không thuộc nhóm DBA/Ops kết nối vào cổng Database hoặc trang quản trị."
      ]
    },
    {
      "stepTitle": "Kiểm thử kết nối quản trị qua IP VPN trước khi đóng cổng Public",
      "actions": [
        "Thử SSH vào VPS bằng IP Tailscale/WireGuard (ví dụ ssh deploy@100.x.y.z) từ máy tính cá nhân và xác nhận hoạt động ổn định.",
        "Kiểm tra lại quyền truy cập VNC/Web Console của nhà cung cấp Cloud hoạt động bình thường làm đường cứu hộ."
      ]
    },
    {
      "stepTitle": "Khóa cổng SSH và dịch vụ nội bộ trên Public Interface",
      "actions": [
        "Trên UFW: thêm rule cho phép cổng 22 (và 9100/3000 nếu cần) chỉ đi qua interface tailscale0 hoặc wg0 (ufw allow in on tailscale0 to any port 22).",
        "Xóa rule mở cổng 22 công khai trên UFW (ufw delete allow 22/tcp) và trên Cloud Security Group (chỉ giữ lại 80/443 và cổng UDP của WireGuard nếu tự host)."
      ]
    },
    {
      "stepTitle": "Kiểm tra rà soát cổng mở từ bên ngoài",
      "actions": [
        "Từ một máy bên ngoài không bật VPN, thử kết nối SSH và các cổng quản trị vào Public IP của VPS: tất cả phải bị từ chối/timeout.",
        "Lập quy trình thu hồi thiết bị ngay trên Tailscale Admin hoặc xóa Peer Public Key trên WireGuard khi nhân sự nghỉ việc."
      ]
    }
  ],
  "rules": [
    "Quy tắc An toàn Đóng cổng: Chỉ xóa rule mở SSH công khai SAU KHI đã đăng nhập thành công qua IP VPN và đã xác nhận có Cloud Console dự phòng.",
    "Với Tailscale trên server Production, nhớ bật Disable Key Expiry (hoặc dùng Auth Key hợp lý) để server không bị rớt khỏi mạng VPN sau 180 ngày.",
    "Không đặt 0.0.0.0/0 vào AllowedIPs của peer server nếu chỉ muốn định tuyến nội bộ (tránh mất kết nối Internet của VPS)."
  ],
  "pitfalls": [
    "Đóng cổng 22 trên UFW trước khi xác nhận dịch vụ Tailscale/WireGuard tự khởi động cùng hệ thống (systemd enable).",
    "Quên tắt Key Expiry cho máy chủ Tailscale dẫn đến sau 6 tháng toàn bộ server tự ngắt khỏi VPN cùng lúc.",
    "Dùng một file cấu hình WireGuard duy nhất chia sẻ cho nhiều kỹ sư thay vì mỗi người một cặp khóa riêng."
  ],
  "checklist": [
    "Mạng mesh Tailscale hoặc WireGuard hoạt động ổn định trên toàn bộ VPS và máy kỹ sư.",
    "Chính sách ACL phân quyền rõ ràng theo nhóm người dùng và nhóm máy chủ.",
    "UFW/Cloud Firewall chỉ mở 80/443 ra Public Internet; cổng 22 và cổng quản trị chỉ nhận kết nối qua interface VPN.",
    "Đã kiểm chứng truy cập cứu hộ qua Cloud VNC Console và thử quét cổng Public từ bên ngoài."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
