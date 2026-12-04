# tvbox-vod

影视仓 / TVBox 点播（影视资源）订阅源，**纯 JSON 接口，不需要 spider jar**。

每日北京时间 03:30 自动重新探测候选采集站，只把当场可连通的写进 `vod.json`。

## 订阅地址

| 用途 | 地址 |
| --- | --- |
| 精简版（仅可连通站点，推荐） | `https://raw.githubusercontent.com/allvinhsw/tvbox-vod/main/vod.json` |
| 全量版（全部候选，可连通置顶） | `https://raw.githubusercontent.com/allvinhsw/tvbox-vod/main/vod_all.json` |

raw 访问不畅时加镜像前缀，例如 `https://ghfast.top/https://raw.githubusercontent.com/allvinhsw/tvbox-vod/main/vod.json`。

## 用法

影视仓 → 设置 → 配置地址 → 粘贴上面的地址 → 确定，回到首页选择该仓库即可。

## 结构

```json
{"warningText":"...","sites":[{"key":"cms_xxx","name":"红牛资源","type":1,
 "api":"https://www.hongniuzy2.com/api.php/provide/vod/?ac=detail",
 "searchable":1,"quickSearch":1,"filterable":1}]}
```

- `type: 1` = maccms10 JSON 采集接口，影视仓原生解析，无需 jar。
- 站点直接对接资源站 API，搜索、分类、播放都走接口自带的 m3u8 线路。

## 说明

- 候选站点清单在 `candidates.json`，想加源改这里再等自动构建，或本地 `python3 build_vod.py`。
- 探测在 GitHub 海外节点进行，部分只对大陆开放的采集站会被判为不可用，因此保留 `vod_all.json`；
  若某站在你那边其实能通，可以把它从 `vod_all.json` 里单独提出来用。
- 采集站资源均为第三方公开接口，失效、限速属正常现象；本仓库只做可用性聚合，不托管任何内容。
