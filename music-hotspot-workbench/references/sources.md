# 数据源和备用入口

## 音乐

- **抖音双榜。** 星愿通常在北京时间 09:40、21:40 更新。官网失败时查同源镜像。 [热歌](https://xingyuan.beer/board/douyin/douyin-music-hot) · [飙升](https://xingyuan.beer/board/douyin/douyin-music-rise) · [采集说明](https://xingyuan.beer/data) · [镜像](https://github.com/gezhongjian/xingyuan-charts-data)
- **汽水。** 星愿快照保留 [热歌](https://xingyuan.beer/board/qishui/qishui-hot) 和 [新歌](https://xingyuan.beer/board/qishui/qishui-new) 的榜期。
- **QQ 音乐。** QQ 官网 [听歌识曲](https://y.qq.com/n/ryqq_v2/toplist/67)、[飙升](https://y.qq.com/n/ryqq_v2/toplist/62)、[抖音热歌](https://y.qq.com/n/ryqq_v2/toplist/60) 各取公开预览，记录实际覆盖深度。
- **酷狗。** 取官方 [飙升榜](https://www.kugou.com/yy/html/rank.html) 和 [识曲榜](https://www.kugou.com/yy/rank/home/1-37361.html?from=rank) 公开首页，保留原版、混音和不同歌手。
- **网易云。** 优先读官网更新日期和曲目元数据，官网取数失败时采用有时间标记的星愿快照。[热歌](https://music.163.com/discover/toplist?id=3778678) · [新歌](https://music.163.com/discover/toplist?id=3779629) · [飙升](https://music.163.com/discover/toplist?id=19723756)
- **补充核对。** `--music-crosscheck` 收录 [Shazam 中国七日识曲榜](https://www.shazam.com/charts/top-200/china) 和 [Apple Music 中国热门歌曲](https://rss.marketingtools.apple.com/api/v2/cn/music/most-played/100/songs.json)，在“展开全部榜单”查阅。Apple 官方超时时优先使用地区可核的星愿快照。

### 导入原声使用增量

将账号内已取得的记录整理为 UTF-8 CSV，命名为「原声使用增量.csv」，放在工作台 HTML 旁。也可给 `collect` 传 `--usage-file <文件>`。表头为：

```csv
平台,日期,原声ID,音乐名称,新增使用人数,新增作品数,数据来源,代表作链接
```

每行对应平台、统计日期和一个原声版本。“平台”填抖音或快手，“日期”填 YYYY-MM-DD，“原声ID”保留平台给出的完整文本。抖音填该日新增使用人数，快手填该日新增作品数，另一列留空。计数用实际整数，平台显示零时才填零。“数据来源”填可回查的完整页面地址，“代表作链接”可留空。工作台选取北京时间今天和昨天的记录，并保留其统计日。相同读数的重复行合并，冲突读数留待核对。[飞瓜抖音指标](https://dy.feigua.cn/help/detail/23/7.html) · [飞瓜快手指标](https://ks.feigua.cn/help/detail/1101/118.html)

- **找试听。** 优先汽水，再查 QQ、网易云等平台。抖音原声页打不开时保留榜单链接。GD 仅作个人备用，接口曾拒绝访问。Embeat 用于找相似配乐。 [GD 站方指南](https://www.bilibili.com/opus/998560809508405289) · [Embeat](https://github.com/gdstudio-org/Embeat/blob/main/README_zh.md)

## 热梗和话题

- 梗 Book 订阅打不开时抽查首页。《断网补全计划》从作者合集取盘点。 [梗 Book 订阅](https://www.gengbook.com/feed.php) · [梗 Book 首页](https://www.gengbook.com/) · [断网补全计划](https://space.bilibili.com/646732586/lists/1737772?type=season)
- 找当下玩法用抖音热榜与挑战榜，查最早何时上榜看归档，查梗解释看词典。 [抖音热点榜](https://www.iesdouyin.com/share/billboard/) · [抖音挑战榜](https://xingyuan.beer/board/douyin/douyin-challenge) · [公开归档](https://github.com/solarhell/hot-search-crawler) · [中文梗 Wiki](https://cnmeme.wiki/developers/api/reference)

## 视频

- 从抖音原声页、歌名加「弹唱／清唱／指弹／合奏」和已核创作者找视频。低粉榜可补找候选。 [抖音低粉榜](https://okdata.online/zh/tools/hot-search/douyin/videos-low-fan/)
- 小红书按题材查原帖。飞瓜 B 站音乐日榜可补新作品与单日新增播放。 [飞瓜 B 站](https://bz.feigua.cn/)
