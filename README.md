# Thiết lập mạng riêng ảo WireGuard / Tailscale bảo vệ cổng quản trị nội bộ

> **Nhóm chuyên môn:** Hạ tầng Cloud, VPS, DevOps & SecOps | **Kho độc lập:** `vbc-official/ops-wireguard-tailscale-admin-mesh` | **Giấy phép:** MIT

Xây dựng lớp mạng riêng ảo (Zero-Trust Admin Mesh) bằng Tailscale hoặc WireGuard để đóng hoàn toàn các cổng quản trị nhạy cảm (SSH 22, PostgreSQL 5432, Redis 6379, Grafana 3000, Portainer) khỏi Internet công khai.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Thiết lập mạng riêng ảo WireGuard / Tailscale bảo vệ cổng quản trị nội bộ** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Đội ngũ kỹ thuật làm việc từ xa (IP động) cần SSH vào nhiều VPS hoặc kết nối trực tiếp vào Database/Grafana một cách an toàn.
- Muốn đóng hoàn toàn cổng SSH 22 trên Public IP để chấm dứt 100% các cuộc tấn công dò mật khẩu tự động.
- Cần kết nối bảo mật giữa nhiều VPS khác nhà cung cấp (ví dụ App VPS ở Singapore nói chuyện với DB VPS hoặc Backup Server).

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `ops-wireguard-tailscale-admin-mesh` để thực hiện: Thiết lập mạng riêng ảo WireGuard / Tailscale bảo vệ cổng quản trị nội bộ."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Thiết lập mạng riêng ảo WireGuard / Tailscale bảo vệ cổng quản trị nội bộ."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Thiết lập mạng riêng ảo WireGuard / Tailscale bảo vệ cổng quản trị nội bộ."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Zero Trust Network Architecture (NIST SP 800-207): không tin cậy mạng công cộng, mọi truy cập quản trị phải xác thực danh tính và mã hóa đầu cuối.
- WireGuard Protocol Specification (mã hóa ChaCha20-Poly1305, Noise_IK) và Tailscale ACL Best Practices.
- Nguyên tắc Giảm bề mặt tấn công: các dịch vụ nội bộ không tồn tại trên Public Internet.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Danh sách máy chủ & thiết bị quản trị** | Các VPS cần tham gia mạng mesh và thiết bị (laptop) của kỹ sư vận hành. |
| **Giải pháp lựa chọn** | Tailscale (dễ triển khai, tích hợp SSO/ACL, hỗ trợ Tailscale SSH) hoặc WireGuard thuần (tự quản lý key). |
| **Các cổng quản trị cần đưa vào VPN** | SSH (22), Grafana (3000), Prometheus (9090), Database (5432) nếu cần kết nối từ máy dev. |
| **Kênh cứu hộ dự phòng** | Xác nhận có VNC/Serial Console trên trang quản trị Cloud phòng trường hợp mất kết nối VPN. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Danh sách máy chủ & thiết bị quản trị": "<Các VPS cần tham gia mạng mesh và thiết bị (lapt>",
  "Giải pháp lựa chọn": "<Tailscale (dễ triển khai, tích hợp SSO/ACL, hỗ t>",
  "Các cổng quản trị cần đưa vào VPN": "<SSH (22), Grafana (3000), Prometheus (9090), Dat>",
  "Kênh cứu hộ dự phòng": "<Xác nhận có VNC/Serial Console trên trang quản t>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Cài đặt Tailscale hoặc WireGuard trên các VPS
  - Với Tailscale: cài đặt tailscale trên từng VPS, chạy tailscale up (khuyến nghị gắn tag như tag:prod-vps và tắt key expiry cho server).
  - Với WireGuard: tạo cặp khóa Private/Public trên mỗi node, cấu hình /etc/wireguard/wg0.conf với dải IP riêng (ví dụ 10.66.0.0/24) và bật systemctl enable --now wg-quick@wg0.

### Bước 2: Thiết lập Access Control List (ACL) theo vai trò
  - Trên Tailscale ACL (hoặc firewall trên giao diện wg0), chỉ cho phép nhóm admin/devops truy cập vào cổng 22 của tag:prod-vps.
  - Chặn các thiết bị nhân sự thông thường không thuộc nhóm DBA/Ops kết nối vào cổng Database hoặc trang quản trị.

### Bước 3: Kiểm thử kết nối quản trị qua IP VPN trước khi đóng cổng Public
  - Thử SSH vào VPS bằng IP Tailscale/WireGuard (ví dụ ssh deploy@100.x.y.z) từ máy tính cá nhân và xác nhận hoạt động ổn định.
  - Kiểm tra lại quyền truy cập VNC/Web Console của nhà cung cấp Cloud hoạt động bình thường làm đường cứu hộ.

### Bước 4: Khóa cổng SSH và dịch vụ nội bộ trên Public Interface
  - Trên UFW: thêm rule cho phép cổng 22 (và 9100/3000 nếu cần) chỉ đi qua interface tailscale0 hoặc wg0 (ufw allow in on tailscale0 to any port 22).
  - Xóa rule mở cổng 22 công khai trên UFW (ufw delete allow 22/tcp) và trên Cloud Security Group (chỉ giữ lại 80/443 và cổng UDP của WireGuard nếu tự host).

### Bước 5: Kiểm tra rà soát cổng mở từ bên ngoài
  - Từ một máy bên ngoài không bật VPN, thử kết nối SSH và các cổng quản trị vào Public IP của VPS: tất cả phải bị từ chối/timeout.
  - Lập quy trình thu hồi thiết bị ngay trên Tailscale Admin hoặc xóa Peer Public Key trên WireGuard khi nhân sự nghỉ việc.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Quy tắc An toàn Đóng cổng: Chỉ xóa rule mở SSH công khai SAU KHI đã đăng nhập thành công qua IP VPN và đã xác nhận có Cloud Console dự phòng.
- Với Tailscale trên server Production, nhớ bật Disable Key Expiry (hoặc dùng Auth Key hợp lý) để server không bị rớt khỏi mạng VPN sau 180 ngày.
- Không đặt 0.0.0.0/0 vào AllowedIPs của peer server nếu chỉ muốn định tuyến nội bộ (tránh mất kết nối Internet của VPS).

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Đóng cổng 22 trên UFW trước khi xác nhận dịch vụ Tailscale/WireGuard tự khởi động cùng hệ thống (systemd enable).
- [!] Quên tắt Key Expiry cho máy chủ Tailscale dẫn đến sau 6 tháng toàn bộ server tự ngắt khỏi VPN cùng lúc.
- [!] Dùng một file cấu hình WireGuard duy nhất chia sẻ cho nhiều kỹ sư thay vì mỗi người một cặp khóa riêng.

### Checklist đầu ra bắt buộc
- [ ] Mạng mesh Tailscale hoặc WireGuard hoạt động ổn định trên toàn bộ VPS và máy kỹ sư.
- [ ] Chính sách ACL phân quyền rõ ràng theo nhóm người dùng và nhóm máy chủ.
- [ ] UFW/Cloud Firewall chỉ mở 80/443 ra Public Internet; cổng 22 và cổng quản trị chỉ nhận kết nối qua interface VPN.
- [ ] Đã kiểm chứng truy cập cứu hộ qua Cloud VNC Console và thử quét cổng Public từ bên ngoài.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/ops-wireguard-tailscale-admin-mesh.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\ops-wireguard-tailscale-admin-mesh` (Windows) hoặc `~/.gemini/config/plugins/ops-wireguard-tailscale-admin-mesh` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/ops-wireguard-tailscale-admin-mesh/` vào `.agents/skills/ops-wireguard-tailscale-admin-mesh` hoặc `.claude/skills/ops-wireguard-tailscale-admin-mesh`.

### Cấu trúc tệp trong Repository
```text
ops-wireguard-tailscale-admin-mesh/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/ops-wireguard-tailscale-admin-mesh/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
