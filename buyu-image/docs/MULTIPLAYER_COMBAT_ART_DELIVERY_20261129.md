# 《灵海仙渔》多人战斗美术补充

本批交付 5 项素材，共 14 张独立 RGBA PNG。6 张静态图和 8 张动画帧的路径、尺寸、锚点、逐图来源与 SHA-256 均已登记。[多人战斗资源清单](../assets/runtime-catalog.multiplayer-combat-v1.json)

| 用途 | 素材与接入信息 |
|---|---|
| 特殊鱼底层光环 | 紫电连锁用紫色分叉电弧，灵爆震海用朱砂外扩震焰，招财金鱼王用暖金方孔钱双环。三张独立图共用 992×640 画布及 (496, 320) 根点，中心透明，置于鱼体图层下方并随鱼体等比缩放。[光环分组清单](../assets/ornaments/multiplayer-v2/manifest.json) |
| 全桌同桌合击徽章 | 玉绿漆面与双鲤金饰，2048×379。动态文案「同桌 X 人合击 ×1.XX」以 `contentRect` [491, 128, 1643, 245) 为安全区。[徽章与预警分组清单](../assets/ui/multiplayer-v2/manifest.json) |
| Boss 反击预警牌 | 紫黑漆面、金铜锐角与左侧玉盾，2048×343。护持灵盾提示的 `contentRect` 为 [492, 115, 1720, 232)。[徽章与预警分组清单](../assets/ui/multiplayer-v2/manifest.json) |
| 护持灵盾反震成功 | 玉色护盾受击回弹，暖金冲击环扩散后消散。8 帧各 672×672，共 420 ms，单次播放。根点 (336, 336) 对齐炮台护盾中心，正上方为金色主反震弧。[反震帧清单](../assets/fx/fx-guard-rebound/manifest.json) |
| 连锁闪电光束段 | 1774×288 紫电贴图，连接点为纹理左右边界的共同半高。支持完整弧段沿 X 平铺或拉伸，Y 保持原比例。左右各两列 RGBA 逐像素相同。[雷链贴图清单](../assets/fx/fx-chain-lightning/manifest.json) |

矩形坐标以贴图左上角为原点，右边及下边为开区间。两张底板的文字由程序动态叠加，示例文案仅见于审核图。每张交付 PNG 的 `.generation.json` 可追溯原生源图、参考图、宿主回执和导出处理。

## 请审核这一批

- 三种光环在浅海、深海中的辨识度，以及合击徽章与预警牌的叠字效果。[光环与战斗 UI](acceptance/multiplayer-v2/combat-hud-review.jpg)
- 护盾回弹及金环扩散的节奏，紫电横向拼接和拉伸的接缝。[战斗特效审核图](acceptance/multiplayer-v2/effects-review.jpg) · [反震播放预览](../assets-preview/clips/fx-guard-rebound.webp)
