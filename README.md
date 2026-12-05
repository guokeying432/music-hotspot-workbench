# 音乐热点监控工作台·大冰的小屋

给音乐博主用的热点选题技能。汇集公开音乐榜单、识曲线索、热点话题与可复拍视频，并生成可按日期翻阅的本地 HTML 工作台。

- [查看技能说明](./music-hotspot-workbench/SKILL.md)
- [下载 Codex 技能包](https://raw.githubusercontent.com/guokeying432/music-hotspot-workbench/main/music-hotspot-workbench-v1.0.1.zip)
- [下载 WorkBuddy 技能包](https://raw.githubusercontent.com/guokeying432/music-hotspot-workbench/main/music-hotspot-workbench-workbuddy-v1.0.1.zip)
- [查看在线示例](https://guokeying432.github.io/music-hotspot-workbench/)

## 安装与使用

- **Codex**：解压后将名称为 `music-hotspot-workbench` 的完整文件夹放进 `~/.agents/skills/`，然后在 Codex 中调用 `$music-hotspot-workbench`。
- **WorkBuddy**：在「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」导入 WorkBuddy 版 ZIP。
- **试用指令**：「用热点监控工作台生成今天的音乐、话题和视频日报，放到当前工作目录。」

采集需要 Python 3.9 或更新版本以及网络。部分平台的原帖指标和试听需要手查，缺失数据会在当期日报中显示。技能在选定的工作目录生成 HTML 和日报归档。
