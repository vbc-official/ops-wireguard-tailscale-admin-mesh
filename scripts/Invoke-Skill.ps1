<#
.SYNOPSIS
PowerShell runner for standalone skill repository ops-wireguard-tailscale-admin-mesh.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/ops-wireguard-tailscale-admin-mesh'
)

$ErrorActionPreference = 'Stop'
$SkillId = '443'
$SkillSlug = 'ops-wireguard-tailscale-admin-mesh'
$RepoUrl = 'https://github.com/vbc-official/ops-wireguard-tailscale-admin-mesh.git'

$RequiredInputs = @(
    @{ Field = 'Danh sách máy chủ & thiết bị quản trị'; Detail = 'Các VPS cần tham gia mạng mesh và thiết bị (laptop) của kỹ sư vận hành.' },
    @{ Field = 'Giải pháp lựa chọn'; Detail = 'Tailscale (dễ triển khai, tích hợp SSO/ACL, hỗ trợ Tailscale SSH) hoặc WireGuard thuần (tự quản lý key).' },
    @{ Field = 'Các cổng quản trị cần đưa vào VPN'; Detail = 'SSH (22), Grafana (3000), Prometheus (9090), Database (5432) nếu cần kết nối từ máy dev.' },
    @{ Field = 'Kênh cứu hộ dự phòng'; Detail = 'Xác nhận có VNC/Serial Console trên trang quản trị Cloud phòng trường hợp mất kết nối VPN.' }
)
$Checklist = @(
    'Mạng mesh Tailscale hoặc WireGuard hoạt động ổn định trên toàn bộ VPS và máy kỹ sư.',
    'Chính sách ACL phân quyền rõ ràng theo nhóm người dùng và nhóm máy chủ.',
    'UFW/Cloud Firewall chỉ mở 80/443 ra Public Internet; cổng 22 và cổng quản trị chỉ nhận kết nối qua interface VPN.',
    'Đã kiểm chứng truy cập cứu hộ qua Cloud VNC Console và thử quét cổng Public từ bên ngoài.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Thiết lập mạng riêng ảo WireGuard / Tailscale bảo vệ cổng quản trị nội bộ'
            Category = 'Hạ tầng Cloud, VPS, DevOps & SecOps'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
