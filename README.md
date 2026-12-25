# 服装扫码入库系统 · 云运维项目

把已有的服装扫码入库系统（原生 JS 单文件 PWA，源码 github.com/pigg226/-shixing）
用 Docker Compose 部署，并加上 Prometheus + Grafana 监控，做成完整的云运维项目。

## 架构

```
浏览器 ──► Nginx (web:8080) ──► 入库系统前端 (web/index.html)
              │
node-exporter (主机指标) ──► Prometheus (9090, 采集+存储, 保留7天)
                                  │
                              Grafana (3000, 看板, 数据源自动配置)
```

- web：Nginx Alpine 托管前端，只读挂载，带健康检查
- node-exporter：采集主机 CPU/内存/磁盘/网络指标
- prometheus：每15秒采集指标，数据存 volume，保留7天
- grafana：可视化看板，数据源通过 provisioning 自动接入 Prometheus

## 启动命令

```bash
cd cloth-ops
cp .env.example .env   # 改掉里面的 Grafana 密码
docker compose up -d        # 后台启动全部服务
docker compose ps           # 查看状态
docker compose logs -f      # 看日志
docker compose down         # 停止（数据卷保留）
docker compose down -v      # 停止并删数据卷
```

访问：
- 入库系统 http://localhost:8080
- Prometheus http://localhost:9090
- Grafana http://localhost:3000 （admin / 你在 .env 里设置的密码）

Grafana 导入主机看板：Dashboards → Import → 输入 ID 1860（Node Exporter Full）。

## 资源占用估算

| 服务 | 内存 | 磁盘镜像 |
|---|---|---|
| Nginx | ~20MB | ~50MB |
| node-exporter | ~20MB | ~25MB |
| Prometheus | 200-500MB | ~300MB |
| Grafana | 100-300MB | ~400MB |
| 合计 | 约 0.5-1GB | 约 1GB（加数据增长） |

笔记本 16GB 内存绰绰有余；云电脑 8GB 也能跑，但别和重型任务同时开。

## 面试讲点

- 为什么 Compose 而不是单容器：多服务编排、服务发现（容器名互访）、数据卷持久化
- 监控链路：exporter 暴露指标 → Prometheus 拉取存储 → Grafana 展示，拉模式的好处
- 健康检查与 restart 策略：服务自愈
- 只读挂载、关闭 Grafana 注册、改默认密码：基础安全
- 数据保留策略：Prometheus 7天 retention 控制磁盘
- 后续演进：加后端 API+数据库、Alertmanager 告警、迁移到 Kubernetes（kind）、GitHub Actions CI/CD

## 笔记本复现步骤

1. 装 Docker Desktop（Windows 需开启 WSL2），确认 `docker --version` 和 `docker compose version`
2. 把本项目文件夹拷到笔记本固态盘（别放外接机械硬盘，会慢）
3. 在项目目录执行 `docker compose up -d`，首次会拉镜像，约1GB
4. 浏览器打开 localhost:8080 / 9090 / 3000 验证
5. Grafana 导入 1860 看板（密码在 .env 里，不要提交到 Git）
6. 练排障：`docker compose logs`、`docker stats`、停掉 web 看健康检查和告警

## Kubernetes

```bash
kind create cluster --name cloth
kubectl apply -k k8s/   # ConfigMap 挂载 web/index.html，30080 显示库存系统
kubectl get pods
```
