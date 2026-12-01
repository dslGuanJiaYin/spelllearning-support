# 拼音学习 · 隐私政策与技术支持

- [隐私政策（Privacy Policy URL）](https://dslguanjiayin.github.io/spelllearning-support/privacy/)
- [技术支持（Support URL）](https://dslguanjiayin.github.io/spelllearning-support/support/)

两个入口按浏览器语言选择页面，默认使用英文。页面底部可手动切换语言，也可通过 `/<语言>/privacy/` 或 `/<语言>/support/` 访问固定语言版本。语言路径为 `zh-Hans`、`en`、`ja`、`fr`、`es`、`pt`、`ar`、`ko` 和 `ru`。

## 更新与发布

1. 在 `locales/` 中编辑相应语言的 JSON。各语言文件包含站点导航、隐私政策和支持文案。`{{email}}` 会生成可点击的联系邮箱。更新政策时同步修改日期字段和 `build_site.py` 中的政策日期。
2. 使用 Python 3.8 或更高版本运行 `python3 build_site.py`。运行 `python3 -m http.server --directory dist 8000` 后可在本机浏览器预览。
3. 在 [独立站点仓库](https://github.com/dslGuanJiaYin/spelllearning-support) 更新同一份文案和源文件，运行 `python3 build_site.py --output docs`，将源文件和生成后的 `docs/` 一起提交到 `main`。GitHub Pages 从该分支的 `/docs` 发布。

`public/assets/` 保存共用样式、浏览器语言匹配脚本和应用图标的网页尺寸副本。应用图标来自 iOS 工程的 AppIcon 资源。
