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

1. 生成并修改本地配置：

```bash
cp .env.example .env
```

编辑 `.env`，把 `PUBLIC_BASE_URL` 改成你的实际访问地址：

```
PUBLIC_BASE_URL=http://192.168.100.200:8000
HOST_PORT=8000
PORT=8000
```

2. 启动服务：

```bash
docker compose up -d --build
```

3. 访问管理首页：

```
http://192.168.100.200:8000/
```

## 配置说明

| 变量 | 示例 | 说明 |
| --- | --- | --- |
| `PUBLIC_BASE_URL` | `http://192.168.100.200:8000` | 首页“复制链接”使用的对外地址，支持 IP 或域名 |
| `HOST_PORT` | `8000` | 宿主机映射端口 |
| `PORT` | `8000` | 容器内监听端口 |

修改 `.env` 后需要重启容器才会生效：

```bash
docker compose up -d --force-recreate
```

如果要把服务放到 80 端口，把 `HOST_PORT` 改为 `80`，并把 `PUBLIC_BASE_URL` 改为 `http://192.168.100.200`（不带端口）。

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
http://192.168.100.200:8000/doc/装修报价系统/需求确认.md
```

浏览器会自动处理中文路径编码。

## Git 与隐私说明

以下本地内容已在 `.gitignore` 中排除，不会上传到 git，本地修改也不会出现在 `git status` 中：

- `.env`：私密配置（访问地址、端口）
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

默认监听 `0.0.0.0:8000`，可通过 `PUBLIC_BASE_URL` 和 `PORT` 环境变量覆盖。
