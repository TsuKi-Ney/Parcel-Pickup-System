# 校园快递代取系统 · Parcel Pickup System

一个面向校园场景的全栈练习项目：让同学、跑腿员和管理员在各自的工作台完成下单、接单、取件核验、配送、收货确认与售后处理。项目重点是**角色边界、订单状态流转和取件码保护**，提供可在本地完整走通的三角色流程。

> 本项目是可本地运行的校园代取业务原型。学校身份认证、短信、支付和照片存储尚未接入真实服务；仓库中的体验账号和默认密钥仅适用于本地环境，不应直接用于生产部署。

## 功能概览

| 角色 | 工作台能力 |
| --- | --- |
| 同学 | 创建及管理订单、维护寝室地址、提交身份资料、授权代收人、确认取件和收货、评价与投诉 |
| 跑腿员 | 查看待接订单摘要、接单、按权限查看取件码、生成临时核验码、更新配送状态、提交送达凭证、查看自己的服务记录 |
| 管理员 | 查看运营指标和取件点热点、审核账号、处理投诉、维护服务规则、处理未取件订单异常、查看操作记录 |

**完整业务链路**

```mermaid
flowchart LR
    A[同学创建订单] --> B[跑腿员接单]
    B --> C[跑腿员查看取件码并发起临时核验]
    C --> D[同学确认取件]
    D --> E[跑腿员配送]
    E --> F[跑腿员提交送达凭证]
    F --> G[同学确认收货]
    G --> H[评价或投诉]
```

- 订单状态依次为 `待接单 → 待取件 → 已取件 → 配送中 → 待确认收货 → 已送达`；未接单订单可取消。
- 跑腿员接单前只看到取件点、楼栋、期望时间等必要信息；寝室号和完整订单信息仅对相关角色开放。
- 取件码在数据库中以 Fernet 密文保存，列表展示脱敏值；查看真实取件码有权限检查和访问记录。
- 送达凭证由跑腿员提交，订单是否完成由同学确认；代收人须由下单同学事先授权。
- 服务费根据后台规则计算并随订单保存；管理员的异常订单操作需要原因并记录审计日志。

## 技术栈

| 层次 | 技术 | 用途 |
| --- | --- | --- |
| 前端 | Vue 3、TypeScript、Vite、Vue Router、Pinia、Axios | 角色工作台、路由权限、状态管理、API 调用 |
| 后端 | Python、FastAPI、Pydantic、SQLAlchemy | REST API、参数校验、业务服务、数据访问 |
| 数据 | SQLite | 本地持久化；首次启动自动建表并初始化体验账号 |
| 安全 | PBKDF2-HMAC-SHA256、HMAC 签名令牌、Fernet | 密码哈希、会话校验、取件码加密 |
| 质量 | pytest、Vue Type Check、GitHub Actions | 关键业务流程测试、类型检查、构建验证 |

## 快速开始

需要 Python 3.11+、Node.js 22+、npm。以下命令在项目根目录执行；前后端分别占用一个终端。

**1. 启动后端**

```powershell
cd backend
python -m venv .venv-local
.\.venv-local\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv-local\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8765 --reload
```

macOS / Linux 将虚拟环境的 Python 路径改为 `.venv-local/bin/python`，复制配置使用 `cp .env.example .env`。

**2. 启动前端**

```powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
npm run dev
```

打开 [http://127.0.0.1:5173/login](http://127.0.0.1:5173/login)。后端交互文档位于 [http://127.0.0.1:8765/docs](http://127.0.0.1:8765/docs)。SQLite 数据库默认生成在 `backend/data/campus_safe_runner.db`，该文件不会提交到仓库。

### 本地体验账号

| 角色 | 账号 | 密码 |
| --- | --- | --- |
| 同学 | `2026120301` | `Student@123` |
| 跑腿员 | `20230099` | `Runner@123` |
| 管理员 | `ADMIN001` | `Admin@123` |

切换角色时退出登录后重新登录。完整的填写示例和角色切换顺序见 [使用指南](docs/user-guide.md)。

## 项目结构

```text
.
├── frontend/                 # Vue 页面、路由、状态管理与 API 客户端
├── backend/
│   ├── app/api/v1/           # 按业务模块组织的接口
│   ├── app/services/         # 状态流转与业务校验
│   ├── app/models/           # SQLAlchemy 数据模型
│   ├── app/schemas/          # 请求与响应模型
│   ├── app/seeds/            # 本地体验账号与初始记录
│   └── tests/                # 接口与完整流程测试
├── docs/                     # 架构、接口、使用流程和业务边界
├── scripts/                  # PowerShell 启动脚本
└── .github/workflows/ci.yml  # 后端测试与前端构建
```

## 设计与验证

核心业务规则放在后端服务层，前端的角色路由与后端的角色校验同时生效。接单使用带状态条件的数据库更新，防止同一订单被重复领取。订单完成需要“跑腿员提交凭证”和“同学确认收货”两个动作，避免跑腿员单方面结束订单。更多细节见 [架构设计](docs/architecture.md) 和 [接口概览](docs/api-overview.md)。

```powershell
cd backend
.\.venv-local\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv-local\Scripts\python.exe -m pytest -q

cd ..\frontend
npm run build
```

本地验证结果：后端 11 项测试通过，前端 TypeScript 检查和生产构建通过。GitHub Actions 会在推送和 Pull Request 时运行同样的检查。

## 文档导航

- [使用指南](docs/user-guide.md)：从下单到售后的完整操作顺序
- [架构设计](docs/architecture.md)：职责划分、状态机、数据和安全边界
- [接口概览](docs/api-overview.md)：按角色列出的主要 API
- [校园业务假设](docs/campus-defaults.md)：当前采用的本地默认规则
- [已知限制与后续计划](docs/limitations.md)：当前原型与真实上线之间的差距

## 使用边界

项目没有接入学校统一身份认证、真实短信通知、在线支付、对象存储或地理围栏；管理员审核为本地人工操作。仓库不会包含本地数据库、环境变量文件或虚拟环境。详细说明见 [已知限制与后续计划](docs/limitations.md)。
