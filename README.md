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

1. 生成并修改本地配置（只需要改端口）：

```bash
cp .env.example .env
```

`.env` 内容：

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

## 配置说明

| 变量 | 示例 | 说明 |
| --- | --- | --- |
| `PORT` | `8000` | 对外暴露的端口，宿主机 `PORT` 映射到容器内部固定端口 8000 |

复制出来的文档链接默认使用 `http://127.0.0.1:<PORT>`，在本机可直接打开。如果从其他机器通过服务器 IP 访问，复制的链接会指向访问者自己的机器；这种情况需要额外设置 `PUBLIC_BASE_URL` 覆盖，默认不需要。

修改 `.env` 后需要重启容器才会生效：

```bash
docker compose up -d --force-recreate
```

如果要改用 80 端口，只需把 `.env` 改成 `PORT=80`，然后访问 `http://127.0.0.1/`。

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

访问地址格式：

```
http://127.0.0.1:8000/doc/装修报价系统/需求确认.md
```

浏览器会自动处理中文路径编码。

## Git 与隐私说明

以下本地内容已在 `.gitignore` 中排除，不会上传到 git，本地修改也不会出现在 `git status` 中：

- `.env`：本地端口配置
- `docs/`：你的本地文档内容（仅 `.gitkeep` 占位文件会提交）
- `docker-compose.override.yml`：本地覆盖配置
- `__pycache__/`、`*.pyc`：Python 缓存

日常只需提交代码文件（`app.py`、`Dockerfile`、`docker-compose.yml`、`requirements.txt`、`.env.example`、`README.md` 等）。克隆仓库后 `docs/` 是空目录，放入自己的 Markdown 文件即可使用。

## 本地直接运行（可选）

不使用 Docker 时，先安装依赖并运行：

```bash
pip install -r requirements.txt
python app.py
```

默认监听 `0.0.0.0:8000`，可通过 `PORT` 环境变量覆盖；首页复制的链接会自动使用 `127.0.0.1:<PORT>`。
