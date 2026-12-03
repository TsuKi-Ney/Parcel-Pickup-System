"""Exercise the order journey with real role switches and route protection."""

import unittest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.db.base import Base
from app.main import app
from app.seeds.bootstrap import seed_demo_data, seed_login_accounts


class OrderJourneyTest(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
        Base.metadata.create_all(self.engine)
        factory = sessionmaker(bind=self.engine)
        with factory() as db:
            seed_demo_data(db)
            seed_login_accounts(db)

        def test_db():
            with factory() as db:
                yield db

        app.dependency_overrides[get_db] = test_db
        self.client = TestClient(app)
        self.token = ""

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()
        self.engine.dispose()

    def call(self, method, path, expected=200, **kwargs):
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        response = self.client.request(method, f"/api/v1{path}", headers=headers, **kwargs)
        self.assertEqual(response.status_code, expected, response.text)
        return response.json()

    def login(self, account, password):
        result = self.call("POST", "/auth/login", json={"account": account, "password": password})
        self.token = result["access_token"]
        return result["user"]

    def test_complete_flow_and_roles(self):
        self.call("GET", "/session/context", expected=401)
        student = self.login("2026120301", "Student@123")
        self.assertEqual(student["role"], "student")
        self.call("GET", "/admin/dashboard", expected=403)
        self.call("GET", "/runner/overview", expected=403)
        self.call("POST", "/runner/orders/1/claim", expected=403, json={"runner_id": student["id"]})
        first = self.call("POST", "/orders", expected=201, json={
            "user_id": student["id"], "pickup_point": "菜鸟驿站东区",
            "dorm_building": "A3", "dorm_room": "406", "pickup_code": "832611",
        })
        order_id = first["id"]
        self.assertEqual(first["estimated_fee"], 3)
        self.call("POST", f"/orders/{order_id}/delegates", expected=201, json={
            "order_id": order_id, "name": "王室友", "relation": "室友", "phone": "13822223333",
        })
        self.call("POST", "/orders", expected=403, json={
            "user_id": student["id"] + 1, "pickup_point": "菜鸟驿站东区",
            "dorm_building": "A3", "dorm_room": "406", "pickup_code": "123456",
        })

        runner = self.login("20230099", "Runner@123")
        self.assertEqual(runner["role"], "runner")
        self.call("GET", "/orders", expected=403)
        self.call("POST", "/orders", expected=403, json={
            "user_id": runner["id"], "pickup_point": "菜鸟驿站东区",
            "dorm_building": "A3", "dorm_room": "406", "pickup_code": "123456",
        })
        self.call("GET", "/admin/dashboard", expected=403)
        pending = self.call("GET", "/runner/overview")["pending_orders"]
        summary = next(item for item in pending if item["id"] == order_id)
        self.assertNotIn("dorm_room", summary)
        self.assertNotIn("user_id", summary)
        self.assertNotIn(order_id, [item["id"] for item in self.call("GET", "/session/context")["orders"]])
        self.call("POST", f"/runner/orders/{order_id}/claim", json={"runner_id": runner["id"]})
        self.call("POST", f"/runner/orders/{order_id}/claim", expected=400, json={"runner_id": runner["id"]})
        delegates = self.call("GET", f"/delivery/orders/{order_id}/delegates")
        self.assertEqual([item["name"] for item in delegates if item["is_verified"]], ["王室友"])
        revealed = self.call("POST", f"/security/orders/{order_id}/reveal-code", json={
            "actor_id": runner["id"], "actor_role": "runner",
        })
        self.assertEqual(revealed["pickup_code"], "832611")
        issued = self.call("POST", f"/security/orders/{order_id}/issue-temp-code", json={
            "actor_id": runner["id"], "actor_role": "runner",
        })

        self.login("2026120301", "Student@123")
        self.call("POST", f"/security/orders/{order_id}/confirm-temp-code", json={
            "actor_id": student["id"], "actor_role": "student", "code": issued["verification_code"],
        })
        self.call("POST", f"/security/orders/{order_id}/issue-temp-code", expected=403, json={
            "actor_id": student["id"], "actor_role": "student",
        })

        self.login("20230099", "Runner@123")
        delivering = self.call("PATCH", f"/runner/orders/{order_id}/status", json={
            "runner_id": runner["id"], "status": "配送中",
        })
        self.assertEqual(delivering["status"], "配送中")
        proof = self.call("POST", f"/delivery/orders/{order_id}/confirm", json={
            "runner_id": runner["id"], "proof_type": "线上签收",
            "recipient_name": student["name"], "location_note": "宿舍楼门口",
        })
        self.assertEqual(proof["sign_status"], "待收件人确认")
        self.assertEqual(next(item for item in self.call("GET", "/session/context")["orders"] if item["id"] == order_id)["status"], "待确认收货")
        self.call("POST", f"/orders/{order_id}/confirm-receipt", expected=403)

        self.login("2026120301", "Student@123")
        self.assertEqual(self.call("GET", f"/orders/{order_id}/proof")["sign_status"], "待收件人确认")
        self.call("POST", f"/orders/{order_id}/confirm-receipt")
        self.call("POST", "/feedback/reviews", expected=201, json={
            "order_id": order_id, "user_id": student["id"], "runner_id": runner["id"],
            "score_speed": 5, "score_attitude": 5, "score_integrity": 5,
        })
        complaint = self.call("POST", "/feedback/complaints", expected=201, json={
            "order_id": order_id, "user_id": student["id"],
            "complaint_type": "超时送达", "description": "希望核实配送过程",
        })
        self.call("PATCH", f"/feedback/complaints/{complaint['id']}", expected=403, json={"status": "已处理"})
        student_context = self.call("GET", "/session/context")
        self.assertIn(order_id, student_context["reviewed_order_ids"])
        self.assertIn(order_id, student_context["complained_order_ids"])

        admin = self.login("ADMIN001", "Admin@123")
        self.assertEqual(admin["role"], "admin")
        self.call("GET", "/admin/dashboard")
        self.call("PATCH", f"/admin/orders/{order_id}", expected=422, json={"status": "已送达"})
        self.call("PATCH", f"/admin/orders/{order_id}", expected=400, json={"action": "cancel", "reason": "测试已完成订单不得取消"})
        self.call("PATCH", f"/admin/users/{admin['id']}", expected=400, json={"is_active": False})
        self.call("POST", "/orders", expected=403, json={
            "user_id": student["id"], "pickup_point": "顺丰校园点",
            "dorm_building": "A3", "dorm_room": "406", "pickup_code": "123456",
        })
        self.call("PATCH", f"/feedback/complaints/{complaint['id']}", json={
            "status": "已处理", "handler_note": "已核实配送过程",
        })
        complaints = self.call("GET", "/feedback/complaints")
        self.assertTrue(any(item["id"] == complaint["id"] for item in complaints))
        self.assertTrue(any(item["action"] == "complaint_update" for item in self.call("GET", "/admin/audit-logs")))

    def test_rules_addresses_and_reopen_audit(self):
        student = self.login("2026120301", "Student@123")
        address = self.call("POST", "/orders/addresses", expected=201, json={
            "user_id": student["id"], "label": "本人宿舍", "campus_zone": "主校区",
            "dorm_building": "A3", "dorm_room": "406", "is_default": True,
        })
        updated = self.call("PUT", f"/orders/addresses/{address['id']}", json={
            "label": "新宿舍", "campus_zone": "主校区", "dorm_building": "A4",
            "dorm_room": "508", "is_default": True,
        })
        self.assertEqual(updated["dorm_room"], "508")
        order = self.call("POST", "/orders", expected=201, json={
            "user_id": student["id"], "pickup_point": "顺丰校园点", "dorm_building": "A4",
            "dorm_room": "508", "pickup_code": "123456", "is_large": True,
        })
        self.assertEqual(order["estimated_fee"], 5)
        runner = self.login("20230099", "Runner@123")
        self.call("POST", f"/runner/orders/{order['id']}/claim", json={"runner_id": runner["id"]})
        admin = self.login("ADMIN001", "Admin@123")
        reopened = self.call("PATCH", f"/admin/orders/{order['id']}", json={"action": "reopen", "reason": "跑腿员临时无法完成取件"})
        self.assertEqual(reopened["status"], "待接单")
        self.assertIsNone(reopened["runner_id"])
        self.assertTrue(any(item["action"] == "order_reopen" for item in self.call("GET", "/admin/audit-logs")))
        self.call("PUT", "/admin/rules/base_fee", json={"value": "4", "description": "普通件服务费"})
        self.login("2026120301", "Student@123")
        self.assertEqual(self.call("GET", "/orders/pricing")["base_fee"], 4)
        self.call("DELETE", f"/orders/addresses/{address['id']}")


if __name__ == "__main__":
    unittest.main()
