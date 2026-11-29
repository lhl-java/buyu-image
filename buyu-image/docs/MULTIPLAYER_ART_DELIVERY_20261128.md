# 《灵海仙渔》多人同桌美术补充

本批交付 16 项、112 张独立 RGBA PNG，其中 42 张静态图和 70 张动画帧。动画共 7 组。尺寸、锚点、帧顺序、逐帧时长、透明检查、源图与 SHA-256 见 [多人美术补充清单](../assets/runtime-catalog.multiplayer-v1.json)。成图待用户视觉审核。

## 请审核这一批

- 横幅文字区、血量与蓄力截断、不同宽度的聊天气泡，以及艺术数字排版示例。[HUD 审核图](acceptance/multiplayer-v1/hud-review.jpg)
- 冰晶在实际海域画面上的覆盖范围。中心 1536×864 像素逐点验证 Alpha 为 0。[冰封叠层审核图](acceptance/multiplayer-v1/ice-frost-in-context.jpg)
- 6 个同桌表情和 3 个联机状态图标的深浅底及实际大小对照。[图标审核图](acceptance/multiplayer-v1/icons-review.jpg)
- 六炮弹头辨识度、焰闪起落、铜钱翻面及中高阶鱼网展开观感。[战斗审核图](acceptance/multiplayer-v1/combat-review.jpg) · [焰闪](../assets-preview/clips/fx-muzzle-flash.webp) · [铜钱](../assets-preview/clips/fx-coin-flight.webp) · [中阶网](../assets-preview/clips/fx-net-mid.webp) · [高阶网](../assets-preview/clips/fx-net-high.webp)
- 三位 Boss 的身份轮廓、怒态动作和半血阶段的根点切换。[游动／攻击／怒态对照](acceptance/motion-coop-v1/boss-enrage-coop-registration.jpg) · [金龙锦鲤](acceptance/motion-coop-v1/34-jinlongli-enrage-coop.webp) · [龙王海龙](acceptance/motion-coop-v1/35-longwang-enrage-coop.webp) · [玄海巨鲸](acceptance/motion-coop-v1/36-xuanjing-enrage-coop.webp)

## 资源索引

| 项 | 画面 | 交付 |
|---|---|---|
| 1 | 鱼潮阵型来袭 | `banner-shoal-arrival`，共用玉绿八卦锦鲤无字横幅，文字安全区覆盖八卦灵阵、双龙戏珠、锦鲤长河、灵龟护阵。 |
| 2 | Boss 来袭 | `banner-boss-arrival`，共用朱砂双龙无字横幅，适用于龙王海龙、金龙锦鲤、玄海巨鲸。 |
| 3 | Boss 血条 | `boss-health-frame`、`boss-health-fill`，1248×240 同画布，填充从左至右，空槽为暗红色。 |
| 4 | 共斗胜利／爆金 | `jackpot-dial-ring`，通透轴心。另附 13 份独立位图 `0–9`、`+`、`×`、`,`，含基线及每字步进。 |
| 5 | 全桌悬赏 | `table-bounty-plaque`，无字纸绢挂牌，目标与奖励在 `contentRect` 内排版。 |
| 6 | 仙气蓄力／狂暴 | `cannon-rage-energy-frame`、`-fill`、`-aura`，1248×240 同画布。满槽光效配合 8 秒狂暴显示，三个层共用锚点。 |
| 7 | 冰封叠层 | `ice-frost-screen`，1920×1080，四周软霜边，透明中心区 `[192,108,1728,972)`。 |
| 8 | 快捷战术与喊话 | 6 个图标按集火 Boss、快放冰封、漂亮点赞、哈哈大丰收、多谢道友、稳住登记。另附 `chat-bubble` 无字底框。 |
| 9 | 炮台弹丸 | 葫芦 `hulu`、云纹 `yunwen`、莲华 `lianhua`、雷霆 `leizhen`、玄冰 `hanjing`、龙吟 `longyu`。均朝画布上方，弹头点位及建议显示尺寸见清单。 |
| 10 | 炮口焰闪 | `fx-muzzle-flash`，6 帧，182 ms 单次播放，根点 (288,488)，朝上，对齐六炮现有注册炮口。 |
| 11 | 本机座位 | `seat-self-halo`，透明中心椭圆高亮。另附 `seat-self-badge` 无字角标。 |
| 12 | 空座位 | `seat-empty-pedestal`，无字斜俯视底盘，附文字区及点击区。 |
| 13 | 飞行铜钱 | `fx-coin-flight`，8 帧 16 FPS 循环，画面内固定币心。 |
| 14 | 两档鱼网 | `fx-net-mid` 为青玉暖金网，`fx-net-high` 为金色高阶网。各 16 帧 16 FPS，单次播放，根点 (197,197)。 |
| 15 | 联机状态 | `teammate-disconnected`、`host-leader`、`invite-friend-to-table` 共三张。 |
| 16 | Boss 共斗怒态 | 三位 Boss 各增加 `enrage-coop`，每套 8 帧 8 FPS。1000×1000 画布，共用首发版本的眼根点 (680,420)，每个 Boss 使用同一组内固定显示比例。 |

## 注册与来源

- 画布、像素坐标和未归一化矩形以左上角为原点。矩形右、下为开区间。缩放量从组级 `sharedDisplayScale`、`uniformDisplayScale` 或 `displaySize` 读取。首发 924 张运行 PNG 和三套首发 `enrage` 保有原索引及哈希。
- 血条与蓄力槽的填充图共享其底框画布，`fillRect` 是可见区。保留左边界并按比例裁切右边界。狂暴透明光层与原底框像素同位。
- 气泡按源像素 `[583, 65, 115, 62]` 顺序取左、上、右、下九宫格边距。尾尖留在固定左下块。以 0.3 的边角比例显示时，最小尺寸约 210×39。
- 冰封霜边使用原生像素分区平移和透明补边，内缘做 Alpha 羽化。艺术数字合排时使用清单中的 `baselinePx`、`lineHeightPx` 和各字 `advancePx`。所有示例标题、奖励额、身份和喊话均在预览上另排。
- 主要源图由宿主管理的内置 `image_gen` 制作。实际返回的模型和质量字段未披露。PNG 旁的 `.generation.json` 登记了源图、原生尺寸、提示词、请求和可查的工具回执，或派生步骤。两张填充条缩小到槽内。三套 Boss 采用新绘动作姿态及独立怒态气流合成。
- 部分原始格留边低于 12% 的参考值，战术表情原表有低 Alpha 的边缘余光。具体帧、数值和处理写在各分组清单。登记后的动画可见区域最小留边均超过 12%。所有运行 PNG 校验了真实 Alpha、尺寸和文件哈希。
