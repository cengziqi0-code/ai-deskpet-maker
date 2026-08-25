# AI 桌宠工坊 (ai-deskpet-maker)

一句话描述性格，生成你的专属桌面宠物形象与设定。纯本地运行，无需任何外部 API Key。

- 输入「名字 + 物种 + 性格描述」，可复现地生成：数值属性、性格标签、配色、问候语、动画节奏。
- 实时预览一只会跳、会眨眼的动画 SVG 桌宠。
- 保存到本地 SQLite，随时回看、下载 SVG 形象或设定 JSON。

> 生成逻辑完全离线、确定性：同样的输入永远得到同一只桌宠（对输入做哈希取种子），不调用任何大模型、不使用随机数或假数据。

## 快速开始

```bash
pip install -r requirements.txt
python -m deskpet            # 默认 http://127.0.0.1:8000 并自动打开浏览器
```

其他参数：

```bash
python -m deskpet --host 0.0.0.0 --port 8000 --no-browser
```

## HTTP 接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/health` | 健康检查 |
| GET | `/api/species` | 支持的物种列表 |
| POST | `/api/pets/preview` | 预览（不落库）：返回设定 + SVG |
| POST | `/api/pets` | 生成并保存，返回设定 + SVG |
| GET | `/api/pets` | 我保存的桌宠列表 |
| GET | `/api/pets/{id}` | 单只桌宠详情 |
| GET | `/api/pets/{id}/avatar.svg` | 下载 SVG 形象 |
| GET | `/api/pets/{id}/spec.json` | 下载设定 JSON |
| DELETE | `/api/pets/{id}` | 删除 |

请求体：`{ "name": "阿咪", "species": "cat", "prompt": "活泼好奇、有点话痨" }`

## 开发与测试

```bash
pip install -r requirements.txt
python -m pytest -q
```

## Docker

```bash
docker compose up --build   # http://127.0.0.1:8000
```

## 许可

MIT
