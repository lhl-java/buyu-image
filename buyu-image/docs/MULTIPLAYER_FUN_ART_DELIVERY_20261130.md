# 《灵海仙渔》多人趣味玩法美术

四项玩法共交付 **18 张透明 RGBA PNG**，包括 10 张静态图和 8 张贯海仙剑终爆帧。延用道家 Q 版的玉绿、米白、暖金细边与如意云纹，用朱砂红穗与红包点出新春氛围。[多人玩法总清单](../assets/runtime-catalog.multiplayer-v3.json)

| 素材 | 交付规格 | 对位与叠字 |
|---|---|---|
| 三国齐心、梁山聚义、齐天闹海 | 3 张 640×640 独立徽章，分别以桃花誓结、层峰义结和金箍棒翻浪区分。[图标清单](../assets/icons/multiplayer-v3/manifest.json) | 中心锚点 (320, 320)，可用于顶部常驻提示及激活横幅。审核尺寸为 42 和 140 像素。 |
| 贯海仙剑飞行体 | 1 张 640×640 静态图，玉刃、金饰、短朱红穗与剑尾灵气。[飞行体清单](../assets/cannons/projectiles/guanhai-xianjian.manifest.json) | 剑尖朝画布上方，正向为 (0, −1)，登记锚点 (320, 198)。 |
| 贯海仙剑终爆 | 8 张 512×512 序列帧，从聚光、剑芒与水爆、扩张浪环过渡到余沫消散。[终爆序列清单](../assets/fx/fx-guanhai-xianjian-burst/manifest.json) | 共同爆心锚点 (256, 256)，按 `frame-00` 至 `frame-07` 单次播放。清单内的毫秒值供美术预览。 |
| 新春仙缘大转盘 | 内盘、外框与指针、中心按钮各 1 张 1024×1024 图。八格各 45°，格面与按钮留空。[界面清单](../assets/ui/multiplayer-v3/manifest.json) | 三层共用圆心 (512, 512)，由下至上依次为可旋转内盘、固定外框与指针、固定按钮。格位叠字和图标随内盘转动。清单登记格心、叠字尺寸和按钮叠字区。 |
| 同桌沾喜气红包 | 1 张 512×512 朱砂红包图标，配玉色鱼鳞封扣与短红穗。[图标清单](../assets/icons/multiplayer-v3/manifest.json) | 中心锚点 (256, 256)，用于海面弹出领取。 |
| 同桌渔王竞速赛 | 1536×192 无字积分条及 256×256 渔王金冠各 1 张。[界面清单](../assets/ui/multiplayer-v3/manifest.json) · [图标清单](../assets/icons/multiplayer-v3/manifest.json) | 四席积分从左至右读取，倒计时居中。金冠头像挂点为 (128, 183)。 |

清单像素坐标以左上为原点，矩形右边和下边为开区间。正式 PNG 均有直通 Alpha 和透明外边。已核对文件尺寸、SHA-256、来源链、八帧顺序、转盘叠放与整周旋转的边缘覆盖，以及竞速条叠字区。原稿由宿主内置图像工具生成，实际模型与质量档位未披露。每张成品旁的 `.generation.json` 记录原生尺寸、原稿、提示词和派生操作。[原稿与生成提示词](../designs/production-v3/multiplayer-v3/)

## 请审核这一批

- 查看三枚徽章的区分度、金冠挂位、四席积分叠字示例和八格转盘的对位。[多人玩法 UI 审核图](acceptance/multiplayer-v3/ui-review.jpg)
- 查看贯海仙剑的朝向和终爆八帧从聚光到消散的变化。[贯海仙剑特效审核图](acceptance/multiplayer-v3/sword-effects-review.jpg)
