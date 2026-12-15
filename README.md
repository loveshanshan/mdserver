# Markdown 文档服务

基于 Python + Docker 的 Markdown 文档预览服务。首页按一级目录分组展示所有文档，支持一键复制访问链接；文档目录以只读方式挂载，不暴露宿主机其他路径。

## 目录结构

```
mdserver/
├── app.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example          # 可提交的环境变量模板
├── .env                  # 本地私密配置，已忽略
├── README.md
└── docs/                 # 本地文档，已忽略（仅 .gitkeep 纳入版本管理）
    ├── 合同计划/
    │   └── 合同计划.md
    ├── 装修报价系统/
    │   └── 需求确认.md
    └── 其他文档/
        └── 说明.md
```

## 快速开始

1. 生成本地配置（最少只需要端口）：

```bash
cp .env.example .env
```

`.env` 最小内容：

```
PORT=8000
```

2. 启动服务：

```bash
docker compose up -d --build
```

3. 访问管理首页：

```
http://127.0.0.1:8000/
```

如果设置了 `ACCESS_TOKEN`，首页地址要加上密钥前缀：

```
http://127.0.0.1:8000/doc-9c4f2a7b1e/
```

## 配置说明

| 变量 | 示例 | 说明 |
| --- | --- | --- |
| `PORT` | `8000` | 对外暴露的端口，映射到容器内部固定的 8000 |
| `PUBLIC_BASE_URL` | `https://require.zhixingtech.top` | 可选。留空时，复制的链接会自动使用你当前浏览器访问用的域名和协议 |
| `ACCESS_TOKEN` | `doc-9c4f2a7b1e` | 可选。设置后首页和文档链接都必须带 `/<密钥>/` 前缀，其他路径一律返回 404 |

修改 `.env` 后需要重启容器才会生效：

```bash
docker compose up -d --force-recreate
```

如果要用 80 端口，只需把 `.env` 改成 `PORT=80`，然后访问 `http://127.0.0.1/`（有密钥时加 `/<密钥>/`）。

## 分享链接说明

- 复制出来的链接会保留中文目录名和文件名，不再是一串 `%E9%99...` 编码；浏览器会自动处理。
- 链接的域名部分默认取自你当前访问的地址。例如你用 `https://require.zhixingtech.top` 打开首页，复制出来的就是 `https://require.zhixingtech.top/...`，不会变成 `127.0.0.1`。
- 如果你的站点经过 Nginx 等反向代理，请确保转发 `Host`、`X-Forwarded-Host`、`X-Forwarded-Proto` 头；或者直接在 `.env` 里设置 `PUBLIC_BASE_URL` 固定地址，固定值优先级最高。

访问地址格式：

```
https://require.zhixingtech.top/<密钥>/doc/wanghuan/集成吊顶系统设计方案.md
```

## 常用命令

```bash
docker compose up -d --build   # 构建并后台启动
docker compose logs -f         # 查看日志
docker compose restart         # 重启
docker compose down            # 停止并移除容器
```

`restart: always` 已配置，容器会随 Docker 服务自动启动。

## 添加文档

不需要重新构建镜像。把 `.md` 文件放入宿主机的 `docs/` 目录任意子目录，刷新管理首页即可：

```
docs/装修报价系统/需求确认.md
```

## Git 与隐私说明

以下本地内容已在 `.gitignore` 中排除，不会上传到 git，本地修改也不会出现在 `git status` 中：

- `.env`：私密配置（端口、访问密钥、可选的固定域名）
- `docs/`：你的本地文档内容（仅 `.gitkeep` 占位文件会提交）
- `docker-compose.override.yml`：本地覆盖配置
- `__pycache__/`、`*.pyc`：Python 缓存

日常只需提交代码文件（`app.py`、`Dockerfile`、`docker-compose.yml`、`requirements.txt`、`.env.example`、`README.md` 等）。克隆仓库后 `docs/` 是空目录，放入自己的 Markdown 文件即可使用。

## 安全建议

设置 `ACCESS_TOKEN` 后，直接访问根路径或 `/doc/...` 会返回 404，只有带密钥前缀的路径可用，能避免别人随手扫到你的文档列表。

注意：拿到任意一条分享链接的人也就知道了密钥，因此仍可以看到首页的完整文档列表。如果需要“一人一链接、只能看指定文档”，就要改成按文档生成独立 token，当前版本暂不支持；如需可以再加。

## 本地直接运行（可选）

不使用 Docker 时，先安装依赖并运行：

```bash
pip install -r requirements.txt
python app.py
```

默认监听 `0.0.0.0:8000`，可通过 `PORT` 环境变量覆盖；复制的链接会自动使用 `127.0.0.1:<PORT>`，除非显式设置 `PUBLIC_BASE_URL`。
