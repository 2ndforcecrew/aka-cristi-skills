# Chande Bootcamp 2026

- 网站：https://www.chandebootcamp.com/
- Awwwards：https://www.awwwards.com/sites/chande-bootcamp-2026
- SOTD：2026-11-30，7.57/10（分项：Design 7.63、Usability 7.15、Creativity 7.94、Content 7.85；DEV 7.37）
- 类型：活动站（越南设计师社群 retreat，2026-10-02~04，河内 Kê Retreat）
- 设计／制作：设计 Kaixa，制作 Lumen Stu；3D 蜂鸟 Gelmi、花 Alexerhart

## 设计亮点

- 三色系统：荧光绿＋墨绿黑＋米白，全部识别点靠高对比（Awwwards 色板 2 色，色值未显示）
- 巨字排版：全部大写、超粗、极度压缩的无衬线标题字，占满半屏；小字标签做对比
- 网格拼贴／瑞士海报式：满屏、无圆角、无留白，首屏切成约 4 列色块＋照片列
- 编号＋姓名条：参与者全部编号（01–06、17–19），档案／年鉴感
- 加载即品牌：全屏深色加载页，大型「52%」数字＋荧光绿进度条同步上升
- 元素：Sticker Wall、Testimonial、Image Scroll、Footer Interaction、Event Agenda

## 动效／技术栈

- 首屏像素马赛克轮播：照片切小方格，绿像素块按波浪逐格显现、变色、位移，肖像轮换；底部进度条
- 滚动 scrub 文字填充：宣言段逐词由灰变亮绿＋半调网点，滚动进度严格绑定；词间嵌眼睛／嘴唇／像素头像
- Lenis 式平滑滚动；横向／视差画廊；跑马灯（嘉宾名单＋页脚姓名墙）；全屏姓名墙菜单（四点按钮开黑菜单，故障乱码感）
- 技术栈（行为推断，未核实源码）：GSAP＋ScrollTrigger、Lenis、Three.js／WebGL 或 Canvas Shader；其余原生 CSS Grid、clip-path、CSS 变量

## 可复用模式

- 三色 token 先定，再谈动效（荧光绿／墨绿黑／米白）
- 加载页本身就是品牌视觉（大数字＋进度条同步）
- 照片全部做成「编号＋姓名条＋色块」卡片组件，动效批量复用

## 来源

- Awwwards 页面：https://www.awwwards.com/sites/chande-bootcamp-2026
- 本地完整分析：~/workspace/your_files/chandebootcamp-参考站分析.md
