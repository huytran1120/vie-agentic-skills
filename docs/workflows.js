/* Homepage planner. The brief stays in this tab. Match phrases locally, then
   use the same ordered skill IDs as the corresponding Remix example. */
(function () {
  'use strict';
  const workflows = {
    manim: {
      name: ['Video toán học với Manim', 'Math video with Manim'],
      terms: 'manim|3blue1brown|3b1b|toan hoc|dinh ly|pythagoras|phuong trinh|ham so|hinh hoc|math|mathematics|theorem|calculus|sine wave',
      example: ['Tạo video giải thích sóng sin từ đường tròn đơn vị.', 'Animate how a unit circle traces a sine wave.'],
      steps: [
        ['manim-composer', 'Chia lời giải thành từng cảnh và mô tả hình minh họa.', 'Storyboard each step of the explanation.'],
        ['manimce-best-practices', 'Viết cảnh Manim CE, kiểm tra công thức và vị trí nhãn.', 'Write Manim CE scenes and check formulas and label placement.'],
        ['manim', 'Render bản nháp và đối chiếu từng hình với lời giải.', 'Render a draft and check each illustration against the explanation.']
      ]
    },
    frontend: {
      name: ['Thiết kế website', 'Website design'],
      terms: 'web|website|websites|landing page|homepage|trang chu|trang web|trang dich|frontend|front end|giao dien|ui|html',
      example: ['Làm landing page cho một studio thiết kế nội thất.', 'Build a landing page for an interior design studio.'],
      steps: [
        ['html-wireframe', 'Phác bố cục và đường đi đến nút hành động chính.', 'Sketch the layout and path to the primary action.'],
        ['frontend-design', 'Dựng giao diện responsive với nội dung của dự án.', 'Build a responsive interface with the project content.'],
        ['web-design-guidelines', 'Kiểm tra bàn phím, độ tương phản và màn hình nhỏ.', 'Check keyboard navigation, contrast and small screens.']
      ]
    },
    'video-creator': {
      name: ['Dựng video', 'Video editing'],
      terms: 'video|videos|vlog|reels|reel|phim|clip|footage|tiktok|shorts|phu de|ffmpeg',
      example: ['Dựng video du lịch 30 giây từ các clip có sẵn, kèm phụ đề.', 'Edit the supplied footage into a 30-second travel video with captions.'],
      steps: [
        ['watch', 'Xem tư liệu và đánh dấu mốc thời gian cần giữ.', 'Review the footage and mark the timestamps to keep.'],
        ['ffmpeg-skill', 'Chuẩn hóa hình và tiếng trên bản sao tư liệu.', 'Prepare consistent video and audio on copies of the source files.'],
        ['editonny', 'Ghép bản nháp rồi kiểm tra nhịp cắt và phụ đề.', 'Assemble a rough cut and review timing and captions.']
      ]
    },
    dashboard: {
      name: ['Dashboard KPI', 'KPI dashboard'],
      terms: 'dashboard|dashboards|kpi|bang dieu khien|bang theo doi',
      example: ['Tạo dashboard theo dõi doanh thu từng tháng từ tệp CSV.', 'Build a monthly revenue dashboard from a CSV file.'],
      steps: [
        ['kpi-dashboard-design', 'Xác định chỉ số, đơn vị và kỳ so sánh.', 'Define metrics, units and comparison periods.'],
        ['data-storytelling', 'Chọn biến động chính và nêu rõ nguồn dữ liệu.', 'Identify key changes and cite the data source.'],
        ['html', 'Dựng dashboard HTML và đối chiếu số liệu với tệp gốc.', 'Build the HTML dashboard and verify totals against the source.']
      ]
    },
    presentation: {
      name: ['Bài thuyết trình', 'Presentation'],
      terms: 'slides|slide|deck|powerpoint|pptx|thuyet trinh|trinh chieu|presentation',
      example: ['Soạn 5 slide báo cáo kết quả quý cho nhóm sản phẩm.', 'Prepare five slides on quarterly results for the product team.'],
      steps: [
        ['presentation-deck', 'Lập dàn ý theo đối tượng và mục tiêu trình bày.', 'Outline the deck for the intended audience and goal.'],
        ['data-storytelling', 'Gắn mỗi luận điểm với bằng chứng có nguồn.', 'Pair each point with sourced evidence.'],
        ['frontend-slides', 'Dựng slide HTML và kiểm tra điều hướng bàn phím.', 'Build HTML slides and test keyboard navigation.']
      ]
    },
    'motion-graphics': {
      name: ['Đồ họa chuyển động', 'Motion graphics'],
      terms: 'motion|animation|animate|animated|hieu ung|chuyen dong|hoat anh',
      example: ['Thiết kế hiệu ứng xuất hiện cho logo và tiêu đề trang.', 'Animate the entrance of the logo and page title.'],
      steps: [
        ['motion-prompt', 'Chọn kiểu chuyển động và mô tả các khung hình chính.', 'Choose the motion and describe the keyframes.'],
        ['ui-motion', 'Dựng hiệu ứng và phiên bản giảm chuyển động.', 'Implement the effect and a reduced-motion alternative.'],
        ['fixing-motion-performance', 'Kiểm tra giật hình và loại bỏ thao tác gây tính lại bố cục.', 'Check for dropped frames and eliminate avoidable layout work.']
      ]
    },
    seo: {
      name: ['Kiểm tra SEO', 'SEO audit'],
      terms: 'seo|sitemap|canonical|indexing|lap chi muc|search console',
      example: ['Kiểm tra SEO và khả năng lập chỉ mục của trang sản phẩm.', 'Audit search visibility and indexing on the product page.'],
      steps: [
        ['seo', 'Xác định trang mục tiêu và ý định tìm kiếm.', 'Identify the target page and search intent.'],
        ['seo-technical', 'Kiểm tra thu thập dữ liệu, canonical và sitemap.', 'Check crawlability, canonicals and sitemap entries.'],
        ['seo-page', 'Đề xuất sửa tiêu đề, nội dung và liên kết nội bộ theo ưu tiên.', 'Prioritize fixes to titles, content and internal links.']
      ]
    },
    'data-visualization': {
      name: ['Trực quan hóa dữ liệu', 'Data visualization'],
      terms: 'du lieu|data|csv|bieu do|chart|charts|visualization|visualisation|plot|do thi',
      example: ['Vẽ biểu đồ so sánh tăng trưởng theo vùng từ bảng dữ liệu.', 'Chart regional growth from a data table.'],
      steps: [
        ['data-storytelling', 'Chọn câu hỏi cần trả lời và kiểm tra nguồn số liệu.', 'Choose the question to answer and inspect the data source.'],
        ['agency-data-visualization-engineer', 'Chọn dạng biểu đồ, trục và nhãn đơn vị phù hợp.', 'Choose the chart type, axes and unit labels.'],
        ['html', 'Xuất bản HTML dễ đọc trên điện thoại kèm bảng số liệu.', 'Produce mobile-friendly HTML with a supporting data table.']
      ]
    },
    portfolio: {
      name: ['Portfolio cá nhân', 'Personal portfolio'],
      terms: 'portfolio|ho so nang luc|trang ca nhan|personal site|personal website',
      example: ['Tạo portfolio giới thiệu ba dự án thiết kế sản phẩm của tôi.', 'Build a portfolio featuring three of my product design projects.'],
      steps: [
        ['portfolio-case-study-writer', 'Viết từng dự án theo vấn đề, đóng góp và kết quả.', 'Describe the problem, contribution and outcome for each project.'],
        ['interactive-portfolio', 'Dựng trang dự án và đường dẫn liên hệ.', 'Build project pages and a contact path.'],
        ['web-design-guidelines', 'Kiểm tra khả năng đọc và điều hướng trên điện thoại.', 'Test readability and navigation on mobile.']
      ]
    },
    'app-screenshot': {
      name: ['Ảnh giới thiệu ứng dụng', 'App store screenshots'],
      terms: 'app store|play store|screenshot|screenshots|anh chup man hinh|anh gioi thieu ung dung',
      example: ['Thiết kế bộ ảnh App Store cho ứng dụng ghi chú.', 'Design App Store screenshots for a notes app.'],
      steps: [
        ['app-store-optimization', 'Chọn lợi ích chính và sắp xếp thứ tự các ảnh.', 'Choose the key benefits and order the screenshots.'],
        ['copywriting', 'Viết một tiêu đề ngắn cho từng tính năng có thật.', 'Write a short headline for each actual feature.'],
        ['store-screenshots', 'Dàn ảnh đúng kích thước và kiểm tra chữ trên màn hình nhỏ.', 'Size the images and check text on small screens.']
      ]
    }
  };

  // Specific deliverables beat generic media. Ask for a choice on ties.
  const priorities = [
    ['manim', 'portfolio', 'app-screenshot', 'seo', 'dashboard', 'presentation'],
    ['motion-graphics', 'data-visualization'],
    ['frontend', 'video-creator']
  ];
  function match(input) {
    const words = ' ' + input.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '')
      .replace(/đ/g, 'd').replace(/[^a-z0-9]+/g, ' ').trim() + ' ';
    for (const group of priorities) {
      const hits = group.filter(id => workflows[id].terms.split('|').some(term => words.includes(' ' + term + ' ')));
      if (hits.length) return hits.length === 1 ? hits[0] : null;
    }
    return null;
  }

  function plan(id, brief, target, language) {
    if (!Object.hasOwn(workflows, id) || !/^[a-z]+$/.test(target)) throw new Error('Invalid workflow or target');
    const flow = workflows[id], en = language === 'en', locale = Number(en);
    const steps = flow.steps.map(([id, vi, english]) => ({ id, text: en ? english : vi }));
    const prompt = [
      brief.trim() || flow.example[locale],
      en ? 'Ask for missing inputs before starting. Use these skills in order.' :
        'Hỏi lại nếu thiếu đầu vào. Dùng lần lượt các skill sau.',
      ...steps.map((step, i) => (i + 1) + '. ' + step.id + ' — ' + step.text),
      en ? 'Report the output files, checks performed and any unresolved issues.' :
        'Báo lại tệp đầu ra, các kiểm tra đã chạy và vấn đề còn lại.'
    ].join('\n');
    const command = './vas install ' + steps.map(step => step.id).join(' ') + ' --target ' + target + ' --mode link';
    return { name: flow.name[locale], steps, prompt, command };
  }

  const api = { match, plan, workflows };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else window.VASWorkflows = api;
})();
