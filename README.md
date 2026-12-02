# Vie Agentic Skill (VAS)

**Thư viện kỹ năng cho trợ lý AI lập trình, có hướng dẫn sử dụng bằng tiếng Việt.**

VAS tập hợp **4.159 skill** thuộc **119 danh mục**, do [Huy Tran](https://github.com/huytran1120) tuyển chọn và duy trì. Bạn có thể tìm quy trình phù hợp với công việc, đọc nội dung rồi cài vào dự án đang dùng với Antigravity, Codex, Claude Code, Cursor, Windsurf, Cline hoặc GitHub Copilot CLI.

**[Mở thư viện skill trên Vercel](https://vie-agentic-skills.vercel.app/)** · [Blog / Hướng dẫn](https://vie-agentic-skills.vercel.app/blog/) · [GitHub Pages — bản cũ](https://huytran1120.github.io/vie-agentic-skills/?lang=vi) · [Xem toàn bộ danh mục](CATALOG.md) · [Báo lỗi hoặc đề xuất](https://github.com/huytran1120/vie-agentic-skills/issues)

Một **skill** là bộ hướng dẫn nghiệp vụ dành cho agent: khi nào áp dụng, cần thông tin gì, các bước thực hiện và cách kiểm tra kết quả. Nội dung chính nằm trong `SKILL.md`; một số skill có thêm mã hỗ trợ, biểu mẫu và tài liệu tham khảo. Cài skill giúp agent tiếp cận quy trình đó; các công cụ, tài khoản hoặc dịch vụ mà quy trình yêu cầu vẫn cần được thiết lập riêng.

## Nội dung

- [Bắt đầu từ website](#bat-dau)
- [Cài và quản lý bằng CLI](#cai-bang-cli)
- [Chọn agent và thư mục cài](#chon-agent)
- [Tìm skill theo công việc](#tim-skill)
- [Các bộ sưu tập chuyên ngành](#bo-suu-tap)
- [Câu hỏi thường gặp](#cau-hoi)
- [Đóng góp và chạy thử dự án](#dong-gop)
- [Nguồn và giấy phép](#nguon-va-giay-phep)

<a id="vietnamese"></a>
<a id="bat-dau"></a>
## Bắt đầu từ website

Đây là cách sử dụng khi bạn muốn cài một skill vào dự án mà không tải toàn bộ kho VAS.

1. Mở [thư viện tiếng Việt](https://vie-agentic-skills.vercel.app/?lang=vi).
2. Tìm theo tác vụ, công nghệ, tác giả hoặc nguồn; dùng bộ lọc danh mục để thu hẹp kết quả.
3. Mở một skill, đọc mô tả và yêu cầu sử dụng, rồi chọn agent đang dùng.
4. Bấm **Copy prompt** ở kết quả hoặc **Copy Agent Prompt** trong trang chi tiết.
5. Dán nội dung đã sao chép vào cuộc trò chuyện với agent trong **dự án cần cài**.

Prompt cung cấp mã skill, thư mục đích và bản kê tệp chính thức. Agent cần quyền truy cập mạng và ghi tệp để tải đủ nội dung, giữ cấu trúc thư mục và kiểm tra SHA-256. Nếu bản cài khác nội dung hoặc có xung đột, prompt yêu cầu agent hỏi trước khi thay thế.

Website chỉ sao chép hướng dẫn; thao tác cài đặt do agent thực hiện trên máy của bạn. Luồng này không tự chạy mã hỗ trợ, cài thêm công cụ hoặc kết nối dịch vụ. Muốn chọn thư mục tuyệt đối, cài toàn máy hoặc dùng liên kết đến kho nguồn, hãy dùng CLI bên dưới.

Sau khi cài, nạp lại danh sách skill nếu ứng dụng yêu cầu. Bạn có thể bắt đầu bằng yêu cầu:

```text
Đọc SKILL.md của skill code-review vừa cài và rà soát phần thay đổi hiện tại.
Nêu lỗi có thể tái hiện, vị trí trong mã nguồn và cách kiểm tra sau khi sửa.
```

<a id="cai-bang-cli"></a>
## Cài và quản lý bằng CLI

CLI là công cụ dòng lệnh để tìm, xem, cài và gỡ skill. Công cụ dùng thư viện chuẩn Python; sau khi có kho trên máy, các lệnh quản lý không cần tải gói từ bên ngoài. Từng skill có thể có yêu cầu công cụ riêng.

### 1. Tải kho VAS

Cần có Git và Python 3.9 trở lên. Các ví dụ dùng `python3`; dự án được kiểm thử tự động với Python 3.11. Trên Windows, nếu Python được gọi bằng `python`, hãy thay `python3` bằng `python` trong các lệnh dưới đây.

```bash
git clone https://github.com/huytran1120/vie-agentic-skills.git
cd vie-agentic-skills
python3 vas.py --help
```

Trên macOS hoặc Linux, có thể dùng `./vas` thay cho `python3 vas.py`.

### 2. Tìm và đọc trước khi cài

```bash
python3 vas.py search "code review"
python3 vas.py show code-review
```

Lệnh `show` hiển thị thông tin nguồn, giấy phép và xem trước 40 dòng đầu. Mở tệp `SKILL.md` tại đường dẫn được hiển thị để đọc toàn bộ hướng dẫn trước khi cài. Chọn vài skill liên quan trực tiếp đến công việc hiện tại để agent dễ sử dụng và bạn dễ quản lý.

### 3. Cài vào đúng dự án

Ví dụ cài `code-review` cho Codex trong một dự án khác với kho VAS:

```bash
python3 vas.py install code-review --target codex --mode copy --dest "/Projects/my-app/.codex/skills"
python3 vas.py status --target codex --dest "/Projects/my-app/.codex/skills"
```

**Thay `/Projects/my-app` bằng đường dẫn thật trên máy.** `--dest` là thư mục **chứa các skill**, không phải thư mục gốc dự án. Trong ví dụ này, nội dung được cài tại `/Projects/my-app/.codex/skills/code-review/`.

Nếu bỏ cả `--dest` và `--global`, CLI cài theo thư mục đang chạy lệnh. Chạy lệnh từ kho VAS sẽ cài vào thư mục agent bên trong chính kho VAS. Để cài cho dự án khác, dùng `--dest` như ví dụ trên hoặc gọi `vas.py` bằng đường dẫn tuyệt đối từ thư mục dự án đó.

### 4. Sử dụng và gỡ khi không còn cần

Mở dự án đích trong agent, nạp lại danh sách skill nếu cần, rồi yêu cầu agent đọc `SKILL.md` và thực hiện tác vụ. Nếu runbook yêu cầu runtime, MCP hoặc tài khoản, hãy thiết lập theo hướng dẫn của skill đó.

Gỡ bản cài bằng **cùng thư mục đích** đã dùng:

```bash
python3 vas.py uninstall code-review --target codex --dest "/Projects/my-app/.codex/skills"
```

### Chọn chế độ và phạm vi cài

| Lựa chọn | Cách hoạt động | Khi nên dùng |
| --- | --- | --- |
| `--mode copy` | Sao chép toàn bộ thư mục skill; bản cài độc lập với kho VAS | Muốn di chuyển hoặc xóa kho VAS sau khi cài |
| `--mode link` | Tạo liên kết tượng trưng đến skill trong kho VAS; đây là chế độ mặc định | Muốn bản cài phản ánh thay đổi trong kho nguồn trên máy |
| `--global` | Cài vào thư mục toàn máy của một agent | Muốn dùng cùng skill ở nhiều dự án |
| `--dest "đường-dẫn"` | Chỉ định trực tiếp thư mục chứa skill | Cài từ kho VAS sang một dự án cụ thể |

Với `link`, cần giữ nguyên vị trí kho VAS. Liên kết phản ánh thay đổi trong kho trên máy, không tự tải phiên bản mới từ GitHub. Với `copy`, cài lại cùng ID vào cùng đích để cập nhật; VAS có thể thay nội dung của bản cài do mình quản lý.

Ví dụ cài toàn máy cho Codex:

```bash
python3 vas.py install code-review --target codex --global --mode copy
python3 vas.py status --target codex --global
python3 vas.py uninstall code-review --target codex --global
```

Không kết hợp `--target all` với `--global`. `--target all` chọn bảy agent trong dự án hiện tại, còn `--all` chọn toàn bộ catalog. Nên chọn skill theo nhu cầu thay vì cài cả catalog.

CLI ghi thông tin quản lý vào `.vas-manifest.json`. Thư mục có sẵn chưa do VAS quản lý, bản kê hỏng hoặc tên thư mục đang thuộc skill khác sẽ bị từ chối và giữ nguyên. Xem phần [xử lý xung đột](#xu-ly-xung-dot) trước khi thay đổi các thư mục đó.

Các lệnh cài/gỡ cùng thư mục đích được tuần tự hóa bằng tệp `.vas.lock`; các thư mục đích khác nhau vẫn có thể xử lý đồng thời. Khóa được hệ điều hành giải phóng khi tiến trình kết thúc, nhưng tệp khóa được giữ lại để các tiến trình cùng dùng một khóa. Không xóa hoặc thay thế tệp này khi CLI đang chạy.

<a id="chon-agent"></a>
## Chọn agent và thư mục cài

Bảng sau là đường dẫn mà CLI VAS sử dụng. Thay giá trị của `--target` và thư mục trong `--dest` cho phù hợp với agent của bạn.

| Agent | Giá trị `--target` | Trong dự án | Toàn máy với `--global` |
| --- | --- | --- | --- |
| Google Antigravity | `antigravity` | `.agents/skills/` | `~/.gemini/antigravity/skills/` |
| OpenAI Codex | `codex` | `.codex/skills/` | `~/.codex/skills/` |
| Claude Code | `claude` | `.claude/skills/` | `~/.claude/skills/` |
| Cursor | `cursor` | `.cursor/skills/` | `~/.cursor/skills/` |
| Windsurf | `windsurf` | `.windsurf/skills/` | `~/.codeium/windsurf/skills/` |
| Cline | `cline` | `.cline/skills/` | `~/.cline/skills/` |
| OpenCode — thư mục universal | `workspace` | `.agents/skills/` | `~/.agents/skills/` |
| Roo Code — thư mục universal | `workspace` | `.agents/skills/` | `~/.agents/skills/` |
| GitHub Copilot CLI | `copilot` | `.github/skills/` | `~/.copilot/skills/` |

CLI còn có `--target workspace` cho `.agents/skills/` và `--target gemini` cho `.gemini/skills/`. Cách ứng dụng phát hiện và kích hoạt skill phụ thuộc agent, phiên bản và cấu hình đang dùng; nếu chưa thấy skill, kiểm tra đường dẫn rồi nạp lại ứng dụng.

OpenCode có thư mục riêng `.opencode/skills/`, Roo Code có `.roo/skills/`; hai ứng dụng cũng đọc thư mục universal `.agents/skills/` theo [tài liệu OpenCode](https://opencode.ai/docs/skills) và [tài liệu Roo Code](https://roocodeinc.github.io/Roo-Code/features/skills/). Trong VAS, dùng `--target workspace` cho lựa chọn universal, hoặc chỉ định thư mục riêng bằng `--dest`. `--target codex` và `--target cline` dành cho Codex và Cline. Các đường dẫn này được kiểm tra ở mức CLI; việc nạp skill cần xác nhận trong phiên bản ứng dụng bạn sử dụng.

Để cài cùng một skill cho cả bảy agent, chạy từ **thư mục dự án đích**, thay đường dẫn đến kho VAS bằng đường dẫn thật:

```bash
python3 /duong-dan/vie-agentic-skills/vas.py install code-review --target all --mode copy
```

<a id="tim-skill"></a>
## Tìm skill theo công việc

Tìm theo công việc bạn cần làm trước, sau đó đọc mô tả và yêu cầu của từng kết quả. Tên skill và từ khóa kỹ thuật thường bằng tiếng Anh; các từ khóa như `security`, `testing`, `react` hoặc tên tác giả giúp tìm chính xác hơn.

| Công việc | Skill để bắt đầu |
| --- | --- |
| Rà soát thay đổi mã nguồn | [`code-review`](skills/code-review/SKILL.md) |
| Xây dựng giao diện web | [`frontend-design`](skills/frontend-design/SKILL.md) |
| Kiểm thử ứng dụng web bằng Playwright | [`webapp-testing`](skills/webapp-testing/SKILL.md) |
| Kiểm tra bảo mật dự án dùng Cloudflare | [`cloudflare-security-audit`](skills/cloudflare-security-audit/SKILL.md) |
| Điều phối quy trình Blender | [`blender-skills/blender-director`](skills/blender-skills/blender-director/SKILL.md) |
| Xử lý tài liệu | [`pdf`](skills/pdf/SKILL.md), [`docx`](skills/docx/SKILL.md), [`pptx`](skills/pptx/SKILL.md), [`xlsx`](skills/xlsx/SKILL.md) |
| Làm việc với truy vấn BigQuery | [`bigquery-sql`](skills/bigquery-sql/SKILL.md) |
| Xử lý video và âm thanh với FFmpeg | [`ffmpeg-skill`](skills/ffmpeg-skill/SKILL.md) |
| Tạo sơ đồ kiến trúc động | [`animated-motion-diagram`](skills/animated-motion-diagram/SKILL.md) |
| Ôn luyện và học tập phương pháp Socrates | [`socratic-tutor`](skills/socratic-tutor/SKILL.md) |

Ví dụ thiết kế giao diện: [10 repo GitHub cho Codex và Claude Code](https://vie-agentic-skills.vercel.app/blog/thiet-ke-ui-voi-ai-10-repo-github/) hướng dẫn chọn skill, viết DESIGN.md và kiểm tra giao diện bằng một ví dụ trang giá.

Một số danh mục để tra cứu:

| Chuyên môn | Mã danh mục | Số skill |
| --- | --- | ---: |
| Phát triển phần mềm | `development` | 230 |
| Bảo mật | `security` | 302 |
| Vận hành và triển khai | `devops` | 216 |
| Điện toán đám mây | `cloud` | 211 |
| Kiểm thử | `testing` | 60 |
| Trí tuệ nhân tạo và học máy | `ai-ml` | 164 |

```bash
python3 vas.py search security --limit 10
python3 vas.py search "Matt Pocock" --limit 40
python3 vas.py list --category testing --limit 10
python3 vas.py categories
python3 vas.py tags
```

Xem [CATALOG.md](CATALOG.md) để tra cứu toàn bộ danh mục. Với skill có tiền tố như `blender-skills/blender-director`, dùng **đầy đủ ID** khi tìm, cài và gỡ.

<details>
<summary>Xem hình minh họa một số nhóm skill</summary>

![Minh họa các nhóm thiết kế giao diện, 3D, video, sơ đồ, dữ liệu và kiểm thử](docs/assets/demos/10-skills-demo-showcase.png)

Các hình là minh họa phạm vi công việc; hãy đọc runbook của từng skill để biết yêu cầu và cách thực hiện.

</details>

<a id="bo-suu-tap"></a>
## Các bộ sưu tập chuyên ngành

Các hướng dẫn chi tiết được tách riêng để bạn chỉ mở phần cần dùng. Số lượng dưới đây là số skill, không tính chủ đề giao diện hoặc tệp tài nguyên đi kèm.

| Bộ sưu tập | Số skill | Nội dung và tài liệu |
| --- | ---: | --- |
| Blender | 94 | Dựng hình, vật liệu, hoạt họa và kết xuất; xem [hướng dẫn Blender](skills/blender-skills/README.md) |
| GameDev | 78 | Quy trình phát triển trò chơi; xem [hướng dẫn GameDev](docs/gamedev.md) |
| Android | 35 | Phát triển và kiểm thử Android; xem [hướng dẫn Android](docs/android.md) |
| Matt Pocock | 35 | Rà soát mã, đặc tả, chia tác vụ và quy trình làm việc; xem [nguồn và bản ghi nhập](data/mattpocock-skills.json) |
| Addy Osmani | 25 | Quy trình kỹ thuật phần mềm; tra theo `addyosmani/agent-skills` trên website hoặc CLI |
| YouTube | 11 | Kế hoạch, kịch bản và xuất bản; xem [hướng dẫn YouTube](skills/youtube-agent-skill/README.md) |
| Hallmark | 1 | Thiết kế website với 50 chủ đề; xem [hướng dẫn Hallmark](docs/hallmark.md) |
| TypeSafe | 1 | Tích hợp Jev để đánh giá dữ liệu và hỗ trợ quyết định trong ứng dụng; xem [hướng dẫn TypeSafe](docs/typesafe.md) |
| UI Unslop | 1 | Tinh chỉnh giao diện; ID `heydamir-unslop`, giấy phép CC-BY-4.0; xem [hướng dẫn UI Unslop](docs/unslop.md) |
| DaVinci Video Editor | 12 | Dựng video với DaVinci Resolve Studio; CC-BY-NC-4.0, giới hạn sử dụng phi thương mại; xem [hướng dẫn DaVinci](docs/video-editor.md) |
| editonny | 1 | Dựng video trên máy, phụ đề và cảnh chuyển động; xem [hướng dẫn editonny](docs/editonny.md) |
| Teardown | 1 | Mô phỏng 3D máy móc cơ khí tương tác và render video 60 fps; xem [hướng dẫn Teardown](docs/teardown.md) |
| Scenario | 167 | Sáng tạo nghệ thuật AI, DCC (Blender, Maya, ZBrush) và Game Engines (Godot, Roblox, Unity, Unreal); xem [hướng dẫn Scenario](docs/scenario.md) |
| Stageshow | 1 | Minh họa giao diện sản phẩm, mockup tương tác và hoạt họa con trỏ; xem [hướng dẫn Stageshow](docs/stageshow.md) |
| Stack Diagram | 1 | Sơ đồ kiến trúc hệ thống, đám mây và hạ tầng công nghệ với logo chính thức; xem [hướng dẫn Stack Diagram](docs/stack-diagram.md) |
| Claude Code Game Studios | 74 | Quy trình studio phát triển game chuyên nghiệp (Godot, Unity, Unreal Engine); xem [hướng dẫn Game Studios](docs/game-studios.md) |
| AI Business Skills | 147 | Tiếp thị, quảng cáo, thương hiệu cá nhân, TMĐT và kinh doanh số; xem [hướng dẫn AI Business Skills](docs/ai-business-skills.md) |
| The Agency | 283 | 283 nhân sự AI chuyên môn hóa (Engineering, Design, Marketing, Product, Security...); xem [hướng dẫn The Agency](docs/agency.md) |
| Social Media Research | 13 | Nghiên cứu mạng xã hội, bóc tách quảng cáo, transcript video và phân tích đối thủ; xem [hướng dẫn Social Media Research](docs/social-media-research.md) |
| n8n Self-Hosting | 1 | Triển khai n8n tự host trên Linux VM bằng Docker Compose, Caddy TLS tự động, Single/Queue Mode (Redis + Postgres + Workers); xem [hướng dẫn n8n Self-Hosting](docs/n8n-mcp.md) |
| Appllama | 2 | Thiết kế ứng dụng di động chuẩn Apple HIG (Expo / React Native) và nghiên cứu UI app top doanh thu; xem [hướng dẫn Appllama](docs/appllama.md) |
| Store Screenshots | 1 | Lên kế hoạch, viết copy và thiết kế ảnh chụp màn hình App Store / Google Play chuẩn chuyển đổi (scene đa lớp, phối cảnh 3D); xem [hướng dẫn Store Screenshots](docs/store-screenshots.md) |
| Effective HTML | 8 | Trực quan hóa tài liệu, wireframe, prototype tương tác, sơ đồ và định hướng sáng tạo HTML; xem [hướng dẫn Effective HTML](docs/effective-html.md) |
| Video Creation | 1 | Làm video hướng dẫn và explainer hoàn chỉnh từ mã nguồn với Remotion (React), kịch bản voiceover, mascot người dẫn hoạt họa, timeline beat-lock và QA đo lường; xem [hướng dẫn Video Creation](docs/video-creation.md) |
| Research Explainer & Manim | 4 | Quy trình chuyển bài báo và ý tưởng khoa học thành video hoạt họa toán/lý/tin phong cách 3Blue1Brown (ManimCE, ManimGL, paper diorama); xem [nguồn và bản ghi nhập](data/research-explainer-import.json) |
| Google Skills | 184 | Bộ kỹ năng chính thức từ Google dành cho Google Cloud (GCP), GKE, BigQuery, Cloud Run, SecOps, Gemini API, Genkit, Google Ads; xem [nguồn và bản ghi nhập](data/google-skills-import.json) |
| Headless | 1 | Thiết lập máy Mac (Apple silicon), Linux (NixOS/Debian/Ubuntu/Fedora) hoặc Windows 11/Server không màn hình qua SSH mà không lộ mật khẩu admin cho agent; xem [nguồn và bản ghi nhập](data/headless-import.json) |
| Motion Prompt | 1 | Từ điển 192 hiệu ứng chuyển động, góc máy, thành phần UI, hiệu ứng landing page và phong cách nhiếp ảnh (`#001`–`#192`) kèm hàm chuẩn Canvas 2D và thông số timing/easing; xem [nguồn và bản ghi nhập](data/motion-prompt-import.json) |
| Socratic Tutor | 1 | Gia sư đàm thoại theo phương pháp Socrates (Jane Street) giúp người học làm chủ chủ đề qua câu hỏi gợi mở; xem [nguồn và bản ghi nhập](data/janestreet-import.json) và [bài viết hướng dẫn](docs/blog/phuong-phap-socratic-cho-ai-agent-gia-su-hoc-tap/index.html) |
| Animated Motion Diagram | 1 | Thiết kế sơ đồ kiến trúc động chuẩn SVG / SMIL / Canvas 2D với logo thương hiệu, dòng chảy dữ liệu trực giao và hiệu ứng hạt năng lượng; xem [hướng dẫn Animated Motion Diagram](skills/animated-motion-diagram/README.md) |
| Homelab Diagram | 1 | Quy trình thiết kế sơ đồ hạ tầng tự host Homelab dạng code trực quan từ YAML sang SVG; xem [bài viết hướng dẫn Homelab](docs/blog/ve-so-do-mang-homelab-bang-ai-agent-tu-yaml-den-svg/index.html) |
| Claude Video | 1 | Xem và bóc tách video bằng hình ảnh và phụ đề (khung hình ffmpeg, phụ đề VTT, WhisperX cục bộ hoặc mô hình đa phương thức Gemini); xem [hướng dẫn Claude Video](docs/claude-video.md) |
| NVIDIA SkillEvaluator | 1 | Đánh giá, chấm điểm và kiểm thử agent skill chuẩn NVIDIA (Tier 1 chất lượng/bảo mật tĩnh, Tier 2 chống trùng lặp, Tier 3 thử nghiệm sandbox với Skill Lift và pass@k); xem [hướng dẫn SkillEvaluator](docs/skillevaluator.md) |
| Reanimate | 1 | Tái tạo từng khung hình (frame-by-frame) hiệu ứng chuyển động từ URL web, video, GIF hoặc cảnh WebGL/Three.js kèm đối chiếu sai lệch tự động; xem [nguồn và bản ghi nhập](data/reanimate-import.json) |
| Huashu Art Motion | 1 | Làm phim đồ họa nghệ thuật đa phong cách (36 phong cách thực chiến + 16 công thức nghiên cứu, 9 ngữ pháp giải thích, engine Canvas/WebGL); xem [nguồn và bản ghi nhập](data/huashu-art-motion-import.json) |
| Anidoodle | 1 | Vẽ tranh tĩnh, doodle động, vòng lặp và phim giải thích 2D/3D hoàn toàn bằng mã nguồn kèm nhạc nền Apache-2.0; xem [nguồn và bản ghi nhập](data/anidoodle-import.json) |
| Cinetic | 1 | Đạo diễn và dựng phim ra mắt sản phẩm (launch films, promo clips) trực tiếp từ mã nguồn với Remotion 4 và HyperFrames; xem [nguồn và bản ghi nhập](data/cinetic-import.json) |
| Blender 5.x Skills (EL4CTEO) | 28 | 28 quy trình kỹ thuật chuyên sâu cho Blender 5.2 LTS / 5.3 `bpy` (slotted actions, geometry nodes, rigging, baking, PBR, weather FX, pipeline automation); xem [nguồn và bản ghi nhập](data/el4cteo-blender-import.json) |
| [Refactoring UI](skills/refactoring-ui/SKILL.md) | 1 | Bộ quy tắc và chẩn đoán giao diện web (visual hierarchy, spacing, typography, contrast, shadows) chuyển hóa từ Refactoring UI kèm script sinh token; xem [nguồn và bản ghi nhập](data/refactoring-ui-import.json) |
| [Boring Marketing Skills](data/boring-marketing-import.json) | 25 | Bộ kỹ năng marketing thực chiến, đo lường gia tăng (incrementality), SEO/AEO/GEO (AI search visibility), Meta Ads, Google Ads và content từ Boring Marketing, LLC; xem [nguồn và bản ghi nhập](data/boring-marketing-import.json) |
| [Logo Design](skills/logo-design/SKILL.md) | 1 | Thiết kế logo và bộ nhận diện thương hiệu chuyên nghiệp từ bản brief đến vector SVG hoàn thiện, kèm thư viện 1.400+ logo thực tế và script kiểm định SVG; xem [nguồn và bản ghi nhập](data/logo-design-import.json) |

Các tài liệu kiểm tra kỹ thuật dùng chung nằm trong [references/](references/), gồm kiểm thử, bảo mật, hiệu năng, khả năng tiếp cận, vận hành và điều phối agent.

<a id="cau-hoi"></a>
## Câu hỏi thường gặp

### Đã cài nhưng agent chưa nhận skill?

Chạy `status` với cùng `--target`, `--dest` hoặc `--global` đã dùng khi cài. Kiểm tra thư mục đích có `SKILL.md`, nạp lại danh sách skill hoặc mở lại dự án. Có thể yêu cầu agent đọc trực tiếp tệp đó. Việc cài thư mục không tự cấu hình MCP, API hoặc công cụ bên ngoài.

### Dùng `link` trên Windows gặp lỗi quyền?

Dùng `--mode copy` nếu môi trường không cho tạo liên kết tượng trưng. Trên Windows, thay `/Projects/my-app` trong ví dụ bằng đường dẫn Windows thật và giữ dấu ngoặc kép nếu có khoảng trắng.

<a id="xu-ly-xung-dot"></a>
### CLI báo xung đột hoặc không cho ghi đè?

VAS giữ nguyên thư mục chưa được quản lý và bản kê không hợp lệ. Kiểm tra nội dung tại đích trước; sao lưu hoặc di chuyển thư mục bạn tự tạo nếu muốn thay bằng bản VAS. Nếu hai ID cùng dùng một tên thư mục, gỡ đúng skill đang sở hữu tên đó trước khi cài skill còn lại. Với `.vas-manifest.json` hỏng, khôi phục bản kê từ bản sao lưu trước khi tiếp tục quản lý bằng CLI.

### Cập nhật skill bằng cách nào?

Cập nhật kho VAS bằng Git khi không có thay đổi cục bộ cần giữ:

```bash
git pull --ff-only
```

Bản cài `link` sẽ đọc nội dung từ kho vừa cập nhật. Bản cài `copy` cần chạy lại lệnh `install` với cùng ID và cùng đích. Nếu đã tự chỉnh bản cài, lưu lại thay đổi trước khi cài lại.

### Skill và tài liệu nguồn có được dịch hết sang tiếng Việt không?

README này là hướng dẫn sử dụng thống nhất bằng tiếng Việt. Tên công cụ, ID, lệnh và nội dung gốc của các skill được giữ để tra cứu, thực thi và bảo toàn nguồn. Bạn có thể yêu cầu agent giải thích quy trình và trả lời bằng tiếng Việt.

<a id="dong-gop"></a>
## Đóng góp và chạy thử dự án

Xem [hướng dẫn đóng góp](CONTRIBUTING.md) để chọn mẫu issue/PR và các bước kiểm tra. Khi tham gia, tuân thủ [quy tắc ứng xử](CODE_OF_CONDUCT.md). Lỗ hổng cần báo riêng theo [chính sách bảo mật](SECURITY.md); các hỗ trợ và giới hạn về khả năng tiếp cận được ghi trong [ACCESSIBILITY.md](ACCESSIBILITY.md).

Để báo lỗi, mở [GitHub Issues](https://github.com/huytran1120/vie-agentic-skills/issues) và ghi rõ ID skill, agent, lệnh đã chạy, hệ điều hành cùng kết quả mong đợi. Khi đề xuất skill mới, kèm nguồn và giấy phép.

Cấu trúc một skill:

```text
skills/<skill-id>/
├── SKILL.md          # Tên, mô tả, danh mục, thẻ và hướng dẫn thực hiện
├── scripts/          # Mã hỗ trợ, nếu có
├── examples/         # Ví dụ sử dụng, nếu có
└── references/       # Tài liệu tham khảo, nếu có
```

Giữ nguyên giấy phép, thông tin tác giả và tài nguyên cần thiết. Sau khi thay đổi metadata hoặc thêm skill, dựng lại chỉ mục:

```bash
python3 vas.py sync
```

Xem giao diện trên máy bằng cách phục vụ **thư mục gốc dự án**:

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

Mở [bản xem trước](http://127.0.0.1:8765/docs/). Phục vụ từ thư mục gốc giúp các liên kết tới `skills/` hoạt động đúng.

Các lệnh kiểm tra dự án; phần giao diện cần Node.js và Chrome/Chromium:

```bash
python3 -B -m unittest discover -s tests -p 'test_*.py'
node --test tests/*.test.cjs
python3 scripts/build_pages.py
```

Trước khi cập nhật giao diện Vercel, chạy `python3 scripts/verify_vercel_ui.py` để kiểm tra catalog, màu/font, bố cục desktop/mobile, Blog và điều hướng bằng trình duyệt. Lệnh yêu cầu Node.js và Chrome/Chromium; thiếu trình duyệt sẽ báo lỗi. Xem [quy tắc giữ UX/UI và các bước kiểm tra trực tiếp](docs/vercel-ui-verification.md) trước khi xuất bản thay đổi giao diện.

Bản dựng website nằm tại `_site/`. **Vercel là nơi phát triển và xuất bản website chính:** [thư viện skill](https://vie-agentic-skills.vercel.app/) và [Blog / Hướng dẫn](https://vie-agentic-skills.vercel.app/blog/). Khi push lên `main`, kết nối GitHub–Vercel sẽ build theo [vercel.json](vercel.json).

**Thống kê truy cập:** xem Visitors và Page Views trong [Vercel Web Analytics](https://vercel.com/huytran1120/vie-agentic-skills/analytics). Build trên Vercel (`VERCEL=1`) tự chèn mã đo vào trang chủ, trang Blog và từng bài viết; dùng endpoint do Vercel cung cấp khi có. Bản xem trước local không chèn mã đo. URL gửi đi bỏ query và fragment, nên các màn hình skill dạng `?skill=...` được gom về `/`; mỗi bài Blog vẫn được thống kê theo đường dẫn riêng. Dữ liệu bắt đầu từ khi mã đo được triển khai, không phải toàn bộ lịch sử truy cập trước đó.

**GitHub Pages giữ nguyên bản đã xuất bản.** Dự án đã bỏ workflow triển khai Pages; các thay đổi mới không cập nhật website cũ, không thay nó bằng trang chuyển hướng và không gỡ website đang chạy.

**Budget dung lượng cho Vercel:** [vercel-budget.json](vercel-budget.json) đặt cảnh báo ở **1 GB** và dừng build khi vượt **1,5 GB** (1 GB = 1.000.000.000 byte). Đây là ngân sách do dự án đặt để kiểm soát tăng trưởng, không phải giới hạn cứng của nhà cung cấp. CI kiểm tra budget này; log báo tổng dung lượng cùng 5 thư mục lớn nhất.

Budget tính toàn bộ tệp xuất bản trong `_site/`, gồm runbook, tài nguyên và manifest; đây không phải dung lượng tải khi mở trang đầu. Chạy lại lệnh build sau khi thêm tài nguyên hoặc nhập bộ skill mới. [pages-budget.json](pages-budget.json) giữ lại để tham khảo mốc cũ 850/900 MB, không còn chặn build Vercel.

**Phân biệt quota Vercel:** theo [thông báo Hobby ngày 16/09/2026](https://vercel.com/changelog/hobby-projects-now-retain-fewer-deployments-to-free-up-storage), 10 GB Deployment Storage là tổng dung lượng các deployment được giữ lại ở cấp team, không phải 10 GB cho mỗi website. Trước khi nhập bộ tài nguyên lớn hoặc nâng budget, xem **Usage → Deployment Storage** và lịch sử deployment của đúng team. [Hạn mức upload bằng CLI](https://vercel.com/docs/limits#static-file-uploads), build cache và [Deployment Storage](https://vercel.com/docs/deployment-storage) là các loại giới hạn khác nhau; dự án đang triển khai qua GitHub–Vercel.

<a id="nguon-va-giay-phep"></a>
## Nguồn và giấy phép

- **Người tuyển chọn và duy trì:** [Huy Tran](https://github.com/huytran1120).
- **Kho dự án:** [huytran1120/vie-agentic-skills](https://github.com/huytran1120/vie-agentic-skills).
- **Nguồn tổng hợp:** xem [ghi nhận tác giả và nguồn](data/source-credits.json), [bản ghi snapshot](data/distribution-snapshot.json) và bản ghi nhập của từng bộ sưu tập.
- **Công cụ VAS:** phát hành theo [giấy phép MIT](LICENSE).
- **Skill và tài nguyên nhập từ nguồn khác:** giữ giấy phép, tác giả và thông báo bản quyền riêng. Kiểm tra `LICENSE`, `NOTICE` và hướng dẫn của skill trước khi sử dụng hoặc phân phối lại; một số bộ có điều kiện khác MIT.

Kho được phát triển từ bản tổng hợp [vietnam-agentic-skills](https://github.com/huytran1120/vietnam-agentic-skills), với snapshot gốc `8dd77cd14fea84ad3a9f51573461a227ae06082e`. Các runbook `pdf`, `docx`, `pptx`, `xlsx` trong VAS là bản thay thế được viết độc lập theo MIT.
