# cloth-ops 云运维项目

服装扫码入库系统的云原生运维改造：前端 + FastAPI 后端 + PostgreSQL，Docker Compose 本地编排，Kubernetes/Helm 部署，Prometheus/Grafana/Alertmanager 监控告警，GitHub Actions CI 构建镜像并推送 GHCR。

## 架构
- web: Nginx 静态前端（镜像 ghcr.io/pigg226/cloth-web）
- api: FastAPI，/health /items /stats（镜像 ghcr.io/pigg226/cloth-api）
- db: PostgreSQL 16，数据卷持久化
- 监控: Prometheus + Grafana + Alertmanager + blackbox-exporter + node-exporter
- K8s: Helm Chart（helm/cloth），Ingress cloth.local，/ 转前端、/api 转后端，HPA 2-5 副本，健康探针

## 本地运行
复制 .env.example 为 .env 并设置密码，然后：
docker compose up -d
前端 http://localhost:8080 ，API http://localhost:8000/health
Prometheus http://localhost:9090 ，Grafana http://localhost:3000 ，Alertmanager http://localhost:9093

## Kubernetes
kind create cluster --config kind-config.yaml
安装 ingress-nginx 与 metrics-server 后：
helm install cloth helm/cloth --set db.password=<your-password>
curl -H "Host: cloth.local" http://localhost/api/health

## CI/CD
GitHub Actions: Compose 启动验证、构建 web/api 镜像、Trivy 漏洞扫描、推送 GHCR（latest + commit SHA）。

## 验证记录
- API 入库与统计接口实测通过
- CI 绿，GHCR 镜像可拉取
- Helm 部署 5 Pod 全 Running，Ingress 通，HPA 读到 CPU，删 Pod 5 秒自愈
- 停 web 故障演练，Alertmanager 收到 WebDown 告警
