# API 概览

基础路径：`/api/v1`。请求除登录外均使用 `Authorization: Bearer <token>`。接口详情与参数模型以运行后的 `/docs` 为准。

## 登录与上下文

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| POST | `/auth/login` | 用本地账号密码登录 |
| GET | `/auth/me` | 当前登录用户 |
| GET | `/session/context` | 当前角色可见的订单及相关记录 |

## 同学

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET / POST | `/orders` | 查看本人订单 / 下单 |
| PATCH | `/orders/{id}` | 修改未接单订单 |
| POST | `/orders/{id}/cancel` | 取消未接单订单 |
| GET / POST | `/orders/addresses` | 查询 / 新增常用地址 |
| PUT / DELETE | `/orders/addresses/{id}` | 修改 / 删除常用地址 |
| GET | `/orders/pricing` | 获取当前参考服务费规则 |
| GET / POST | `/orders/{id}/delegates` | 查看 / 授权代收人 |
| GET | `/orders/{id}/proof` | 查看送达凭证 |
| POST | `/orders/{id}/confirm-receipt` | 确认收货 |
| POST | `/security/verify` | 提交身份资料供管理员审核 |
| POST | `/security/orders/{id}/confirm-temp-code` | 输入临时核验码确认取件 |
| GET / POST | `/feedback/reviews` | 查看本人评价 / 发表评价 |
| GET / POST | `/feedback/complaints` | 查看本人投诉 / 发起投诉 |

## 跑腿员

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/runner/overview` | 待接订单摘要和楼栋路线看板 |
| POST | `/runner/orders/{id}/claim` | 接单 |
| PATCH | `/runner/orders/{id}/status` | 开始配送 |
| POST | `/security/runner/profile` | 提交个人资料供管理员审核 |
| POST | `/security/orders/{id}/reveal-code` | 按权限查看真实取件码 |
| POST | `/security/orders/{id}/issue-temp-code` | 生成临时核验码 |
| GET | `/delivery/orders/{id}/delegates` | 查看同学授权的代收人 |
| POST | `/delivery/orders/{id}/confirm` | 提交送达凭证，等待同学确认 |
| GET | `/delivery/orders/{id}/proof` | 查看已提交凭证 |
| GET | `/feedback/credit/me` | 查看自己的服务评价与统计 |

## 管理员

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/admin/dashboard`、`/admin/hotspots` | 运营指标与热点 |
| GET | `/admin/orders` | 订单总览 |
| PATCH | `/admin/orders/{id}` | 未取件订单异常重开 / 取消，必须填写原因 |
| GET / PATCH | `/admin/users`、`/admin/users/{id}` | 用户列表 / 审核与账号状态维护 |
| GET / PUT | `/admin/rules`、`/admin/rules/{key}` | 规则列表 / 更新可编辑规则 |
| GET | `/admin/audit-logs` | 最近 100 条管理员操作记录 |
| GET / PATCH | `/feedback/complaints`、`/feedback/complaints/{id}` | 投诉列表 / 更新处理状态和说明 |

## 跨角色安全接口

`POST /security/orders/{id}/reveal-code` 允许订单所有者和已接单跑腿员在业务允许的阶段调用。`GET /security/orders/{id}/access-logs` 还会根据订单参与关系限制访问。请求体中的 `actor_id` 与 `actor_role` 必须和当前登录账号一致。
