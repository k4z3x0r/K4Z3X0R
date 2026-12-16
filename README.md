<img src="assets/cybersecurity.svg" width="100%" alt="Nguyễn Ngọc Anh Tú · An ninh mạng · Phân tích ngược DEX, Smali, ELF64 · Phòng vệ mạng và DNS trên iOS">

# Nguyễn Ngọc Anh Tú · An ninh mạng

Mình **phân tích ngược DEX và ELF64** để tìm hiểu cách ứng dụng hoạt động và thay đổi qua từng phiên bản. Trên iOS, mình nghiên cứu **phòng vệ mạng và DNS**, tập trung vào quyền riêng tư và các trường hợp chặn nhầm kết nối.

[Hồ sơ nghiên cứu](https://k4z3x0r.github.io/) · [Báo cáo bảo mật](SECURITY.md) · [Trang cá nhân](https://nguyenngocanhtu.duckdns.org/)

<!-- featured:start -->
### Bản phát hành mới

**Android** · Ổn định [v1.153.0](https://github.com/k4z3x0r/kazexor-patches/releases/tag/v1.153.0) · Thử nghiệm [v1.154.0-dev.2](https://github.com/k4z3x0r/kazexor-patches/releases/tag/v1.154.0-dev.2)

**iOS** · Ổn định [v3.2.7-apex](https://github.com/k4z3x0r/NguyenNgocAnhTu/releases/tag/v3.2.7-apex)

**234 sao** · **224,035 lượt tải** trên 6 kho · [Thống kê](https://k4z3x0r.github.io/#stats)

Đồng bộ lúc **03:44 · 17/12/2026** (UTC+7) · [Lịch sử tự cập nhật](https://github.com/k4z3x0r/K4Z3X0R/actions/workflows/dashboard.yml)
<!-- featured:end -->

## Nghiên cứu

**[Android · Phân tích ngược và kiểm chứng bản dựng](https://github.com/k4z3x0r/kazexor-patches)**

[Ghi chép theo ứng dụng](https://github.com/k4z3x0r/kazexor-patches/blob/main/research/INDEX.md) · [Kết quả thử trên thiết bị](https://k4z3x0r.github.io/#android) · [Xác minh nguồn gốc bản dựng](https://github.com/k4z3x0r/kazexor-patches/blob/main/docs/PATCHES.md)

**[iOS · Phòng vệ mạng và DNS](https://github.com/k4z3x0r/NguyenNgocAnhTu)**

[Danh mục quy tắc mạng](https://github.com/k4z3x0r/NguyenNgocAnhTu/blob/master/Rules/README.md) · [Tra cứu chính sách định tuyến](https://k4z3x0r.github.io/#ios)

<details>
<summary>English · Cybersecurity research</summary>

I work in information security, focusing on **reverse engineering DEX and ELF64 binaries** and **network and DNS defense on iOS**. My public work includes [Android research notes](https://github.com/k4z3x0r/kazexor-patches/blob/main/research/INDEX.md), [release provenance checks](https://github.com/k4z3x0r/kazexor-patches/blob/main/docs/PATCHES.md) and [iOS network rules](https://k4z3x0r.github.io/?lang=en#ios).

</details>

<details>
<summary>Công cụ và tài nguyên khác</summary>

- [VMware Workstation và Fusion](https://github.com/k4z3x0r/VMware-Workstation-Pro-For-broadcom) · Tra cứu phiên bản, nguồn tải và mã SHA-256.
- [GDrive Turbo Copy](https://github.com/k4z3x0r/GDrive_Turbo_Copy) · Sao chép thư mục và tiếp tục sau khi gián đoạn.
- [WebFilm](https://github.com/k4z3x0r/bypass-webfilm) · Phím tắt cho trình phát video trên trình duyệt.

[Lộ trình](ROADMAP.md) · [Tài liệu](https://k4z3x0r.github.io/#docs) · [Thống kê](https://k4z3x0r.github.io/#stats) · [Đóng góp](CONTRIBUTING.md)

</details>

<details>
<summary><strong>Tình trạng kiểm thử và các bản phát hành gần đây</strong></summary>

<!-- dashboard:start -->
## Tình trạng dự án

Cập nhật lúc 03:44 ngày 17/12/2026 (UTC+7) · [Lịch sử kiểm tra](https://github.com/k4z3x0r/K4Z3X0R/actions/workflows/dashboard.yml)

| Dự án | CI | Ổn định | Thử nghiệm | Vấn đề | PR | Sao | Lượt tải | Đẩy mã |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| [Android](https://github.com/k4z3x0r/kazexor-patches) | [✅ Đạt](https://github.com/k4z3x0r/kazexor-patches/actions/runs/49870657775) | [v1.153.0](https://github.com/k4z3x0r/kazexor-patches/releases/tag/v1.153.0) | [v1.154.0-dev.2](https://github.com/k4z3x0r/kazexor-patches/releases/tag/v1.154.0-dev.2) | [23](https://github.com/k4z3x0r/kazexor-patches/issues) | [1](https://github.com/k4z3x0r/kazexor-patches/pulls) | 98 (+5) | 222,576 (+9,849) | 17/12 |
| [iOS](https://github.com/k4z3x0r/NguyenNgocAnhTu) | [✅ Đạt](https://github.com/k4z3x0r/NguyenNgocAnhTu/actions/runs/49877617643) | [v3.2.7-apex](https://github.com/k4z3x0r/NguyenNgocAnhTu/releases/tag/v3.2.7-apex) | — | [0](https://github.com/k4z3x0r/NguyenNgocAnhTu/issues) | [0](https://github.com/k4z3x0r/NguyenNgocAnhTu/pulls) | 79 (+2) | 1,459 (+4) | 17/12 |
| [GDrive](https://github.com/k4z3x0r/GDrive_Turbo_Copy) | [✅ Đạt](https://github.com/k4z3x0r/GDrive_Turbo_Copy/actions/runs/49877474586) | [v2.5.0](https://github.com/k4z3x0r/GDrive_Turbo_Copy/releases/tag/v2.5.0) | — | [0](https://github.com/k4z3x0r/GDrive_Turbo_Copy/issues) | [0](https://github.com/k4z3x0r/GDrive_Turbo_Copy/pulls) | 25 | 0 | 17/12 |
| [VMware](https://github.com/k4z3x0r/VMware-Workstation-Pro-For-broadcom) | [✅ Đạt](https://github.com/k4z3x0r/VMware-Workstation-Pro-For-broadcom/actions/runs/49877486309) | [v1.0.0](https://github.com/k4z3x0r/VMware-Workstation-Pro-For-broadcom/releases/tag/v1.0.0) | — | [0](https://github.com/k4z3x0r/VMware-Workstation-Pro-For-broadcom/issues) | [0](https://github.com/k4z3x0r/VMware-Workstation-Pro-For-broadcom/pulls) | 10 | 0 | 17/12 |
| [WebFilm](https://github.com/k4z3x0r/bypass-webfilm) | [✅ Đạt](https://github.com/k4z3x0r/bypass-webfilm/actions/runs/49877495638) | [v5.0.0](https://github.com/k4z3x0r/bypass-webfilm/releases/tag/v5.0.0) | — | [0](https://github.com/k4z3x0r/bypass-webfilm/issues) | [0](https://github.com/k4z3x0r/bypass-webfilm/pulls) | 19 | 0 | 17/12 |
| [Hồ sơ](https://github.com/k4z3x0r/K4Z3X0R) | [⏳ Đang chạy](https://github.com/k4z3x0r/K4Z3X0R/actions/runs/49900514400) | — | — | [0](https://github.com/k4z3x0r/K4Z3X0R/issues) | [0](https://github.com/k4z3x0r/K4Z3X0R/pulls) | 3 | 0 | 17/12 |

CI hiển thị lần chạy gần nhất trên nhánh chính. Chỉ hiện bản thử nghiệm phát hành sau bản ổn định. Lượt tải tính theo tệp đính kèm các bản phát hành công khai.
Số trong ngoặc là thay đổi so với 2026-12-16.

**10 vấn đề đang mở có nhãn `bug`** · 1 PR đang mở · 2 lượt kiểm tra thất bại ở lần có kết luận gần nhất theo quy trình và nhánh.

**Tăng trưởng qua 3 lần ghi nhận từ 2026-12-15 đến 2026-12-17**

- Sao `▁▄█` 221 → 234 (+13)
- Lượt tải `▁▅█` 198,493 → 224,035 (+25,542)

**Các bản phát hành gần đây**

- 17/12/2026 · Android · [v1.154.0-dev.2](https://github.com/k4z3x0r/kazexor-patches/releases/tag/v1.154.0-dev.2) · thử nghiệm
- 17/12/2026 · Android · [v1.154.0-dev.1](https://github.com/k4z3x0r/kazexor-patches/releases/tag/v1.154.0-dev.1) · thử nghiệm
- 17/12/2026 · Android · [v1.153.0](https://github.com/k4z3x0r/kazexor-patches/releases/tag/v1.153.0) · ổn định
- 15/12/2026 · iOS · [v3.2.7-apex](https://github.com/k4z3x0r/NguyenNgocAnhTu/releases/tag/v3.2.7-apex) · ổn định
- 04/12/2026 · VMware · [v1.0.0](https://github.com/k4z3x0r/VMware-Workstation-Pro-For-broadcom/releases/tag/v1.0.0) · ổn định
- 04/12/2026 · WebFilm · [v5.0.0](https://github.com/k4z3x0r/bypass-webfilm/releases/tag/v5.0.0) · ổn định

**Cần kiểm tra**

- [Android · PR #261 · CodeQL chưa có kết luận · 8779c492](https://github.com/k4z3x0r/kazexor-patches/runs/153782305844)
- [Android · dev · Release](https://github.com/k4z3x0r/kazexor-patches/actions/runs/49899372925)
- [Android · dev · CI](https://github.com/k4z3x0r/kazexor-patches/actions/runs/49899372913)
<!-- dashboard:end -->

</details>

<details>
<summary><strong>Đồ họa hoạt động, dự án và liên kết cá nhân</strong></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset=".github/brand/banner.png">
  <img src="assets/hero-dark.gif" width="100%" alt="Hoạt động trên GitHub của Nguyễn Ngọc Anh Tú">
</picture>

<p align="center">
  <a href="https://github.com/k4z3x0r/NguyenNgocAnhTu"><img src="assets/card-ios-dark.svg" width="49.4%" alt="NguyenNgocAnhTu — Network & DNS Defense" /></a>&nbsp;&nbsp;<a href="https://github.com/k4z3x0r/kazexor-patches"><img src="assets/card-android-dark.svg" width="49.4%" alt="kazexor-patches — Binary & Bytecode Reverse Engineering" /></a>
</p>

<p align="center">
  <a href="https://github.com/k4z3x0r/bypass-webfilm"><img src="assets/card-webfilm-dark.svg" width="32.6%" alt="bypass-webfilm — Web Anti-Detection" /></a>&nbsp;&nbsp;<a href="https://github.com/k4z3x0r/GDrive_Turbo_Copy"><img src="assets/card-gdrive-dark.svg" width="32.6%" alt="GDrive_Turbo_Copy — Resilient Cloud Ops" /></a>&nbsp;&nbsp;<a href="https://github.com/k4z3x0r/VMware-Workstation-Pro-For-broadcom"><img src="assets/card-vmware-dark.svg" width="32.6%" alt="VMware Archive — Hypervisor Lab" /></a>
</p>

<div align="center">
  <img src="assets/secops-dark.gif" width="100%" alt="k4z3x0r — Live Security Telemetry, Cryptographic Attestation & Defense Posture" />
</div>

<p align="center">
  <a href="https://nguyenngocanhtu.duckdns.org/"><img src="assets/link-portal-dark.svg" width="15.8%" alt="Portal" /></a>&nbsp;<a href="https://t.me/NguyenNgocAnhTu"><img src="assets/link-telegram-dark.svg" width="15.8%" alt="Telegram" /></a>&nbsp;<a href="https://www.facebook.com/NguyenNgocAnhTu.VN"><img src="assets/link-facebook-dark.svg" width="15.8%" alt="Facebook" /></a>&nbsp;<a href="https://www.instagram.com/k4z3x0r"><img src="assets/link-instagram-dark.svg" width="15.8%" alt="Instagram @k4z3x0r" /></a>&nbsp;<a href="https://www.tiktok.com/@k4z3or"><img src="assets/link-tiktok-dark.svg" width="15.8%" alt="TikTok @k4z3or" /></a>&nbsp;<a href="https://open.spotify.com/playlist/2Zbm6nDJfZOqhb6WhZDJf4"><img src="assets/link-spotify-dark.svg" width="15.8%" alt="Spotify Playlist" /></a>
</p>

</details>
