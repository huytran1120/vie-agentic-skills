"""Projects and localized briefs for the static Remix gallery."""

WORKFLOWS = {
    "manim": {
        "name": "Manim",
        "format": "Python · Manim CE",
        "blog": "tao-video-khoa-hoc-manim-3b1b",
        "files": ("sine.py",),
        "demo": "sine.html",
        "skills": ("manim-composer", "manimce-best-practices", "manim"),
        "vi": {
            "title": "Từ đường tròn đến sóng sin",
            "intro": "Kéo thanh góc để thấy độ cao của điểm trên đường tròn vẽ nên sóng sin. Tải mã Python để dựng cảnh với Manim Community.",
            "caption": "Mô phỏng trên trình duyệt. Kéo θ từ 0° đến 360° và quan sát hai chấm vàng.",
            "input": "Cần Python và Manim Community. Lưu sine.py rồi chạy manim -ql sine.py SineWave để xem bản nháp.",
            "steps": ("Chia cảnh thành ba phần gồm bán kính quay, đường chiếu và đường cong.",
                      "Dùng cùng một góc cho hai điểm để đường chiếu luôn nằm ngang.",
                      "Render bản nháp, kiểm tra tung độ ở 0°, 90°, 180°, 270° và 360°."),
            "prompt": "Dùng manim-composer, manimce-best-practices và manim để giải thích y = sin(θ) cho học sinh lớp 10. Lập dàn cảnh rồi tạo sine.py với lớp SineWave cho Manim Community. Cho điểm quay một vòng trong 8 giây. Nối ngang điểm đó với đồ thị đang vẽ, dùng màu khác nhau cho quỹ đạo và đường chiếu. Dùng Text để tránh phụ thuộc LaTeX. Render bằng manim -ql sine.py SineWave và kiểm tra 5 mốc cách nhau 90°. Trả đường dẫn MP4, lệnh đã chạy và lỗi còn lại.",
        },
        "en": {
            "title": "From a circle to a sine wave",
            "intro": "Drag the angle to see a rotating point trace a sine wave. Download the Python scene and render your own version in Manim Community.",
            "caption": "Browser simulation. Drag θ from 0° to 360° and follow the two gold dots.",
            "input": "Requires Python and Manim Community. Save sine.py and run manim -ql sine.py SineWave for a draft.",
            "steps": ("Plan three beats for the spinning radius, projection and curve.",
                      "Drive both points with one angle to keep the projection horizontal.",
                      "Render a draft and check the height at 0°, 90°, 180°, 270° and 360°."),
            "prompt": "Use manim-composer, manimce-best-practices and manim to explain y = sin(θ) to high school students. Storyboard the scene, then write sine.py with a SineWave class for Manim Community. Rotate a point once in 8 seconds. Connect it horizontally to the emerging graph. Use distinct colours for the curve and projection. Use Text to avoid a LaTeX dependency. Render with manim -ql sine.py SineWave and verify the five quarter-turn positions. Return the MP4 path, command and any errors.",
        },
    },
    "frontend": {
        "name": "Frontend",
        "format": "HTML · CSS · Canvas",
        "blog": "tu-prompt-den-landing-page-voi-codex-va-claude-code",
        "files": ("forma.html",),
        "demo": "forma.html",
        "skills": ("html-wireframe", "frontend-design", "web-design-guidelines"),
        "vi": {
            "title": "Landing page cho studio thiết kế",
            "intro": "Xem cách Forma giới thiệu ba tác phẩm đồ họa tạo bằng Canvas. Đổi tên studio, bảng màu và lời mời hành động để làm trang của bạn.",
            "caption": "Bấm Next project để đổi tác phẩm. Mở Studio để thử hộp thoại giới thiệu.",
            "input": "Tải forma.html và mở bằng trình duyệt. Tất cả mã và hình vẽ nằm trong một tệp.",
            "steps": ("Phác bố cục cho màn hình hẹp và rộng, ưu tiên tên studio và tác phẩm.",
                      "Tạo hình bằng Canvas, thêm nút đổi tác phẩm và hộp thoại giới thiệu.",
                      "Dùng bàn phím thử nút và hộp thoại, kiểm tra tràn ngang ở 320 px."),
            "prompt": "Dùng html-wireframe, frontend-design và web-design-guidelines để dựng landing page cho studio Forma. Phác bố cục điện thoại và desktop, rồi tạo một tệp forma.html chạy offline với CSS và JS nội tuyến. Dùng nền kem, tiêu đề lớn và ba tác phẩm Canvas đổi được bằng nút Next project. Thêm hộp thoại Studio có thể đóng bằng Escape. Kiểm tra ở 320, 390 và 1440 px, thử Tab và Enter. Trả tệp HTML và báo rõ các bước đã kiểm tra.",
        },
        "en": {
            "title": "A design studio landing page",
            "intro": "Explore three generative Canvas studies in the Forma portfolio. Adapt the studio name, palette and call to action for your own site.",
            "caption": "Use Next project to change artwork. Open Studio to try the introduction dialog.",
            "input": "Download forma.html and open it in a browser. All code and graphics live in one file.",
            "steps": ("Sketch narrow and wide layouts that put the name and artwork first.",
                      "Draw the studies on Canvas and add project switching and a studio dialog.",
                      "Test keyboard navigation and check for horizontal overflow at 320 px."),
            "prompt": "Use html-wireframe, frontend-design and web-design-guidelines to build a landing page for Forma studio. Sketch mobile and desktop layouts, then deliver one offline forma.html with inline CSS and JS. Use a cream background, large type and three Canvas studies with a Next project button. Add a Studio dialog that closes with Escape. Test at 320, 390 and 1440 px and try Tab and Enter. Return the HTML file and report which checks ran.",
        },
    },
    "video-creator": {
        "name": "Video Creator",
        "format": "MP4 · SRT · 12 s",
        "blog": "bo-skill-dung-video",
        "files": ("dalat.mp4", "dalat.srt"),
        "skills": ("watch", "ffmpeg-skill", "editonny"),
        "vi": {
            "title": "Đà Lạt trong ba cảnh quay",
            "intro": "Dựng video du lịch 12 giây từ ba đoạn phim. Xem bản hoạt họa mẫu, tải MP4 và dùng lại mốc thời gian trong tệp phụ đề SRT.",
            "caption": "Hoạt họa minh họa · 960 × 540 · 24 fps · không âm thanh. Chuyển cảnh ở giây 4 và 8.",
            "input": "Chuẩn bị ba clip trong footage/, FFmpeg và ffprobe. Kiểm tra môi trường editonny trước khi dựng. Giữ nguyên video gốc.",
            "steps": ("Xem khung hình trên máy, chọn ba đoạn dài bốn giây và ghi mốc cắt.",
                      "Cắt trên bản sao, chuẩn hóa khung hình 16:9 và tốc độ 24 fps.",
                      "Ghép bản nháp, căn phụ đề SRT và kiểm tra thời lượng bằng ffprobe."),
            "prompt": "Dùng watch ở chế độ local, ffmpeg-skill và editonny để dựng video Đà Lạt 12 giây từ các clip của tôi trong footage/. Kiểm tra công cụ và hỏi nếu thiếu đầu vào. Không tải dữ liệu lên mạng hoặc ghi đè tệp gốc. Chọn ba đoạn 4 giây, ghi tên tệp và mốc cắt. Ghép thành video 16:9 ở 24 fps, xuất draft.mp4 và draft.srt bằng tiếng Việt. Kiểm tra tổng thời lượng bằng ffprobe, xem lại giây 4 và 8 và báo lỗi còn lại.",
        },
        "en": {
            "title": "Đà Lạt in three shots",
            "intro": "Cut a 12-second travel film from three clips. Preview the animated example, download the MP4 and reuse the timing in the SRT file.",
            "caption": "Silent animation · 960 × 540 · 24 fps. Cuts at 4 and 8 seconds.",
            "input": "Prepare three clips in footage/, FFmpeg and ffprobe. Check the editonny setup before editing. Preserve the originals.",
            "steps": ("Inspect frames locally, choose three four-second segments and record timecodes.",
                      "Trim copies, match their aspect ratio to 16:9 and set 24 fps.",
                      "Assemble a draft, time the SRT captions and verify duration with ffprobe."),
            "prompt": "Use watch in local mode, ffmpeg-skill and editonny to cut a 12-second Đà Lạt travel film from my clips in footage/. Check tools and ask for missing inputs. Keep data local and preserve the originals. Pick three four-second segments, documenting filenames and timecodes. Assemble a 16:9 film at 24 fps. Export draft.mp4 and English captions in draft.srt. Verify the duration with ffprobe, review cuts at 4 and 8 seconds and report remaining issues.",
        },
    },
}


def example(title, intro, caption, inputs, steps, brief):
    return dict(title=title, intro=intro, caption=caption, input=inputs, steps=steps, prompt=brief)


def project(slug, name, skills, blog, vi, en):
    filename = slug + ".html"
    for lang, text in (("vi", vi), ("en", en)):
        lead = (f"Dùng {', '.join(skills)} để tạo {filename} chạy offline. " if lang == "vi"
                else f"Use {', '.join(skills)} to build a standalone offline {filename}. ")
        check = (" Thử bằng bàn phím và ở chiều rộng 320 px. Trả tệp và kết quả kiểm tra." if lang == "vi"
                 else " Test keyboard controls and a 320 px viewport. Return the file and test results.")
        text["prompt"] = lead + text["prompt"] + check
    WORKFLOWS[slug] = dict(name=name, skills=skills, blog=blog, vi=vi, en=en,
                           format="HTML · Offline", demo=filename, files=(filename,))


project(
    "dashboard", "Dashboard", ("kpi-dashboard-design", "data-storytelling", "html"),
    "tao-slide-nghien-cuu-powerpoint-va-truc-quan-khoa-hoc-voi-ai-agent",
    example("Doanh thu theo quý", "Từ sáu con số đến bảng doanh thu tương tác. Chuyển quý để xem tổng và tháng bán tốt nhất.",
            "Chọn Q1, Q2 hoặc H1. Số liệu giả lập, đơn vị nghìn USD.",
            "Chuẩn bị doanh thu từng tháng theo cùng một đơn vị. Ghi rõ tháng thiếu dữ liệu.",
            ("Chốt doanh thu thuần và khoảng thời gian.", "So sánh giá trị từng tháng trên cùng thang đo.",
             "Đổi bộ lọc và đối chiếu tổng với dữ liệu gốc."),
            "Vẽ biểu đồ cột từ doanh thu giả lập tháng 1–6 lần lượt là 12, 18, 15, 21, 24, 30 nghìn USD. "
            "Thêm tổng, tháng cao nhất và bộ lọc Q1, Q2, H1. Giữ trục từ 0 đến 30. Kiểm tra các tổng 45, 75 và 120."),
    example("Quarterly revenue dashboard", "Turn six numbers into a dashboard. Switch quarters to compare totals and find the strongest month.",
            "Select Q1, Q2 or H1. Fictional revenue in thousands of USD.",
            "Use one currency across months. Flag gaps in the series.",
            ("Define net revenue and the reporting period.", "Compare months on a consistent scale.",
             "Filter the data and check totals against the source."),
            "Plot fictional Jan–Jun revenue of 12, 18, 15, 21, 24 and 30 thousand USD as bars. "
            "Show the total, peak month and Q1, Q2, H1 filters. Keep a 0–30 scale. Verify totals of 45, 75 and 120."),
)

project(
    "presentation", "Presentation", ("presentation-deck", "data-storytelling", "frontend-slides"),
    "tao-slide-nghien-cuu-powerpoint-va-truc-quan-khoa-hoc-voi-ai-agent",
    example("Pitch deck trong bốn slide", "Giới thiệu Loop, dịch vụ mượn đồ dùng trong khu phố. Thử chuyển từng slide từ vấn đề đến lời mời thử nghiệm.",
            "Dùng phím ← → hoặc nút chuyển trang. Loop là dự án giả định.",
            "Chuẩn bị vấn đề, người dùng, giải pháp và mục tiêu thử nghiệm. Đánh dấu mọi giả định.",
            ("Chốt một thông điệp cho mỗi slide.", "Kể câu chuyện qua ví dụ chiếc máy khoan ít dùng.",
             "Tạo bản trình chiếu có phím điều hướng và số trang."),
            "Tạo pitch deck cho Loop, thư viện đồ dùng khu phố giả định. Bốn slide gồm lời hứa, vấn đề máy khoan ít dùng, "
            "cách mượn và lời mời 20 hộ dùng thử. Không bịa số liệu tăng trưởng. Hỗ trợ nút, phím mũi tên và số trang."),
    example("A four-slide startup pitch", "Pitch Loop, a neighbourhood lending library. Walk through the problem, proposed service and invitation to a pilot.",
            "Use ← → or the on-screen controls. Loop is a fictional project.",
            "Bring a problem, audience, solution and pilot goal. Label assumptions.",
            ("Pick one message per slide.", "Build the story around a rarely used drill.",
             "Add keyboard navigation and page numbers."),
            "Pitch Loop, a fictional neighbourhood lending library. Cover the promise, an idle drill, how borrowing works "
            "and a call for 20 pilot households. Do not invent growth figures. Add buttons, arrow keys and slide numbers."),
)

project(
    "motion-graphics", "Motion Graphics", ("motion-prompt", "ui-motion", "fixing-motion-performance"),
    "thu-vien-motion-prompt-192-hieu-ung-canvas-2d",
    example("Chuyển động cho logo Orbit", "Dựng màn xuất hiện logo bằng các vòng elip. Kéo thanh thời gian để xem từng nhịp chuyển động.",
            "Nhấn Play để chạy 3 giây hoặc kéo thanh thời gian. Mẫu chỉ chạy khi bạn yêu cầu.",
            "Chuẩn bị tên thương hiệu và màu chủ đạo. Bản mẫu dùng SVG nội tuyến.",
            ("Chọn nhịp xoay và xuất hiện nối tiếp.", "Gắn vị trí từng vòng vào cùng một mốc thời gian.",
             "Kiểm tra phát lại, tạm dừng và chế độ giảm chuyển động."),
            "Tạo intro SVG 3 giây cho Orbit bằng các elip xoay lệch nhịp và chữ hiện dần. "
            "Thêm phát, dừng, tua và phát lại. Không tự chạy. Chỉ thay đổi transform và opacity khi chạy."),
    example("Animate the Orbit logo", "Build a brand reveal from rotating ellipses. Scrub through the sequence to inspect how each ring settles.",
            "Press Play for a three-second reveal or scrub the timeline. Motion starts on demand.",
            "Bring a brand name and palette. The demo uses inline SVG.",
            ("Choose a staggered rotation.", "Map every ring to the same timeline.",
             "Check pause, replay and reduced motion."),
            "Create a three-second Orbit SVG intro with staggered ellipse rotation and a fading wordmark. "
            "Include play, pause, scrub and replay. No autoplay. Animate only transforms and opacity."),
)

project(
    "seo", "SEO", ("seo", "seo-technical", "seo-page"), "toi-uu-seo-va-ai-search",
    example("Báo cáo SEO theo mức ưu tiên", "Đọc bằng chứng, lọc lỗi cản trở lập chỉ mục và mở hướng dẫn sửa cho từng URL.",
            "Lọc theo mức độ rồi mở từng dòng. Dữ liệu giả lập trên example.com, không quét website.",
            "Khi làm thật, cung cấp HTML, mã phản hồi và URL bạn có quyền kiểm tra.",
            ("Xác định những trang cần xuất hiện trong tìm kiếm.", "Tìm chỉ thị noindex và canonical trỏ sai đích.",
             "Ghi lý do, cách sửa và bước kiểm chứng trên từng trang."),
            "Lập báo cáo minh họa cho example.com. Trang /shop cần lập chỉ mục nhưng có noindex, /tea có canonical về trang chủ, "
            "/about thiếu mô tả. Lọc lỗi chặn và cảnh báo. Mỗi dòng có bằng chứng, cách sửa, cách kiểm tra lại. Ghi rõ dữ liệu giả lập."),
    example("Prioritise an SEO audit", "Inspect evidence, isolate indexing blockers and open the proposed fix for each URL.",
            "Filter by severity and expand a row. This is a fictional example.com report with no live scan.",
            "For a real review, supply HTML, response codes and URLs you are authorised to inspect.",
            ("Identify intended search pages.", "Check noindex directives and canonical targets.",
             "Document the cause, fix and verification for each page."),
            "Build a fictional example.com report. /shop should be indexed but has noindex, /tea points its canonical to home, "
            "and /about lacks a description. Filter blockers and warnings. Include evidence, fixes and retests. Label the data as fictional."),
)

project(
    "data-visualization", "Data Visualization", ("data-storytelling", "agency-data-visualization-engineer", "html"),
    "ve-so-do-kien-truc-flat-editorial-svg-diagram-design",
    example("100 chuyến đi trong thành phố", "Khám phá cách mọi người di chuyển qua lưới 100 chấm. Chọn một phương tiện để xem tỷ lệ.",
            "Mỗi chấm là một chuyến đi giả lập. Chọn từng nhãn để tô sáng nhóm tương ứng.",
            "Chuẩn bị số chuyến theo nhóm. Xác định rõ tổng trước khi tính phần trăm.",
            ("Đặt câu hỏi về cơ cấu phương tiện.", "Gán mỗi chuyến cho đúng một chấm và ghi số cạnh nhãn.",
             "Cho chọn nhóm bằng bàn phím và công bố kết quả bằng chữ."),
            "Biểu diễn 100 chuyến đi giả lập gồm 42 xe đạp, 28 xe buýt, 18 đi bộ và 12 ô tô trên lưới 10 × 10. "
            "Thêm nút tô sáng từng nhóm và số liệu đọc được không cần phân biệt màu. Kiểm tra tổng bằng 100."),
    example("100 trips across town", "Explore how people get around with a hundred-dot chart. Pick a transport mode to see its share.",
            "Each dot is one simulated trip. Choose a label to isolate that mode.",
            "Supply mutually exclusive counts and check the denominator.",
            ("Ask how the trips break down.", "Give each trip one dot and print counts beside labels.",
             "Make categories keyboard selectable and announce the selection."),
            "Plot 100 fictional trips as a 10 × 10 dot grid with 42 by bike, 28 by bus, 18 on foot and 12 by car. "
            "Highlight a mode on selection, show counts without relying on colour and check that the total is 100."),
)

project(
    "portfolio", "Portfolio", ("portfolio-case-study-writer", "interactive-portfolio", "web-design-guidelines"),
    "nang-tam-gu-tham-my-ui-ux-design-taste-frontend",
    example("Portfolio cá nhân của Linh", "Xem hai dự án thiết kế của Linh và chuyển qua lại giữa câu chuyện, vai trò và sản phẩm bàn giao.",
            "Chọn Tide hoặc Peak để đổi cả minh họa lẫn mô tả. Nhân vật và dự án đều hư cấu.",
            "Chuẩn bị hai dự án bạn được phép chia sẻ, vai trò và sản phẩm thực tế của bạn.",
            ("Viết ngắn gọn nhiệm vụ và phần việc cá nhân.", "Đồng bộ tác phẩm với nội dung khi chuyển dự án.",
             "Kiểm tra độ tương phản và thứ tự focus."),
            "Dựng portfolio cho Linh, nhà thiết kế hư cấu. Hai nút Tide và Peak chuyển giữa áp phích biển và nhận diện đường núi. "
            "Vẽ SVG, nêu vai trò và sản phẩm bàn giao, không bịa kết quả kinh doanh."),
    example("Linh’s design portfolio", "Explore two design projects. Switch between the illustrations, creative roles and deliverables.",
            "Select Tide or Peak to change both artwork and description. The designer and projects are fictional.",
            "Bring two projects you can share, your role and the work you delivered.",
            ("Describe the brief and your contribution.", "Switch the artwork and narrative together.",
             "Check contrast and focus order."),
            "Build a fictional portfolio for Linh. Tide and Peak buttons switch between a coastal poster and a trail identity. "
            "Draw SVG artwork, describe the role and deliverables, and do not invent business outcomes."),
)

project(
    "app-screenshot", "App Screenshot", ("app-store-optimization", "copywriting", "store-screenshots"),
    "thiet-ke-anh-app-store",
    example("Ảnh giới thiệu ứng dụng Focus", "Thử ba bố cục quảng bá cho ứng dụng hẹn giờ. Chuyển giữa màn hình đếm giờ, lịch và thống kê.",
            "Chọn từng ảnh để xem cỡ lớn. Focus là ứng dụng giả lập. Mở demo riêng để lưu ảnh PNG.",
            "Khi làm ảnh phát hành, dùng ảnh chụp thật và xác nhận kích thước kho ứng dụng yêu cầu.",
            ("Chọn ba tính năng có thể nhìn thấy trên màn hình.", "Viết mỗi ảnh một lợi ích ngắn.",
             "Giữ nguyên giao diện thật và kiểm tra chữ khi thu nhỏ."),
            "Tạo bộ ba ảnh giới thiệu Focus với màn hình mẫu gồm đếm giờ, lịch và thống kê. Vẽ bằng Canvas, cho chọn "
            "và tải từng PNG 1080 × 1920. Ghi rõ đây là bản concept, chưa phải ảnh phát hành. Không bịa số người dùng."),
    example("App screenshots for Focus", "Explore three promotional compositions for a timer app, from the countdown to the calendar and weekly stats.",
            "Select a poster to enlarge it. Focus is fictional. Open the standalone demo to save a PNG.",
            "For publication, supply genuine screenshots and check the target store dimensions.",
            ("Select three visible features.", "Write a short benefit for each screen.",
             "Preserve the real interface and review the captions at thumbnail size."),
            "Design three Focus concept posters with fictional timer, calendar and statistics screens. Use Canvas, "
            "select each and export 1080 × 1920 PNGs. Mark them as concepts, not store-ready assets. Do not invent user counts."),
)

# The draft is a static, hand-authored version of the same brief. The adjacent
# note names the limitation illustrated by that version, not an agent score.
COMPARISONS = {
    "manim": (("motion-graphics", "data-visualization"),
              "Bảng giá trị cho biết độ cao tại năm góc nhưng chưa cho thấy cách điểm quay vẽ đường cong.",
              "Five values show the height at each angle but leave the movement between them unexplained."),
    "frontend": (("portfolio", "app-screenshot"),
                 "Danh sách chỉ có tên tác phẩm. Người xem chưa thể khám phá hình dáng từng mẫu.",
                 "A list gives the titles without showing the shapes of the projects."),
    "video-creator": (("motion-graphics", "presentation"),
                      "Ba cảnh rời chưa có nhịp cắt hoặc phụ đề theo thời gian.",
                      "The three shots have no edit points or timed captions yet."),
    "dashboard": (("data-visualization", "presentation"),
                  "Phải tự cộng theo quý và dò tháng cao nhất từ bảng số liệu.",
                  "Finding quarterly totals and the peak month takes a manual calculation."),
    "presentation": (("dashboard", "motion-graphics"),
                     "Một slide chứa cả vấn đề, cách làm và lời mời, người nghe phải đọc mọi thứ cùng lúc.",
                     "A single slide asks the audience to read the problem, solution and invitation at once."),
    "motion-graphics": (("manim", "video-creator"),
                        "Logo tĩnh chưa diễn tả được thứ tự xuất hiện của từng vòng.",
                        "The still logo does not show the entrance sequence of the rings."),
    "seo": (("frontend", "dashboard"),
            "Danh sách thẻ HTML chưa phân biệt lỗi chặn lập chỉ mục với phần mô tả còn thiếu.",
            "Raw tags do not distinguish an indexing blocker from a missing description."),
    "data-visualization": (("dashboard", "manim"),
                           "Số chuyến nằm trong từng dòng riêng, khó đối chiếu với tổng số.",
                           "Individual counts make it hard to see each mode’s share of the total."),
    "portfolio": (("frontend", "seo"),
                  "Tên dự án chưa thể hiện vai trò của Linh hay sản phẩm bàn giao.",
                  "Project names alone leave out Linh’s role and the work delivered."),
    "app-screenshot": (("portfolio", "presentation"),
                       "Ba màn hình đặt cạnh nhau, chưa có tiêu đề giải thích lợi ích.",
                       "Three screens sit side by side without headlines explaining their benefits."),
}
