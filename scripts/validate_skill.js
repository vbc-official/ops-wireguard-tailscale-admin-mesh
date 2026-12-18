#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
