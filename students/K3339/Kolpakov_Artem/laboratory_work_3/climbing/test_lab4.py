from django.contrib.auth.models import User
from django.test import SimpleTestCase
from rest_framework.test import APITestCase

from .models import Ascent, AscentParticipant, Climber, Mountain


class CorsTests(SimpleTestCase):
    def test_preflight_allows_frontend_json_and_token_headers(self):
        response = self.client.options(
            "/api/ascents/", HTTP_ORIGIN="http://127.0.0.1:5173",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="authorization,content-type",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Access-Control-Allow-Origin"], "http://127.0.0.1:5173")
        self.assertIn("authorization", response["Access-Control-Allow-Headers"])
        self.assertIn("POST", response["Access-Control-Allow-Methods"])
        self.assertNotIn("Access-Control-Allow-Credentials", response)

    def test_unknown_origin_is_not_allowed(self):
        response = self.client.options(
            "/auth/token/login/", HTTP_ORIGIN="https://unknown.example",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        )
        self.assertNotIn("Access-Control-Allow-Origin", response)

    def test_cors_is_present_on_unauthorized_response(self):
        response = self.client.get("/api/ascents/", HTTP_ORIGIN="http://localhost:5173")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response["Access-Control-Allow-Origin"], "http://localhost:5173")


class GroupWorkflowTests(APITestCase):
    def setUp(self):
        self.staff = User.objects.create_user("staff4", password="Lab4-Staff-9371", is_staff=True)
        self.client.force_authenticate(self.staff)
        self.mountain = Mountain.objects.create(name="Казбек", elevation_m=5033, country="Грузия", region="Кавказ")
        self.members = [Climber.objects.create(full_name=name, address="Москва") for name in ["Анна", "Олег", "Иван"]]
        self.plan = {
            "mountain": self.mountain.pk, "route_description": "Через метеостанцию",
            "planned_start_at": "2026-07-01T06:00:00+03:00",
            "planned_end_at": "2026-07-03T18:00:00+03:00",
            "participant_ids": [member.pk for member in self.members[:2]],
        }

    def create_group(self):
        response = self.client.post("/api/ascents/", self.plan, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        return response.data

    def completion(self, group):
        return {
            "actual_start_at": "2026-07-01T07:00:00+03:00",
            "actual_end_at": "2026-07-03T16:00:00+03:00",
            "group_success": True, "group_notes": "Без происшествий",
            "participants": [{"id": member["id"], "is_successful": True} for member in group["participants"]],
        }

    def test_plan_and_members_are_saved_together_and_retained_results_survive_edit(self):
        group = self.create_group()
        self.assertEqual(len(group["participants"]), 2)
        retained = group["participants"][0]
        AscentParticipant.objects.filter(pk=retained["id"]).update(is_successful=True)
        response = self.client.patch(f"/api/ascents/{group['id']}/", {
            "participant_ids": [retained["climber"], self.members[2].pk],
        }, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        participants = {row["climber"]: row for row in response.data["participants"]}
        self.assertTrue(participants[retained["climber"]]["is_successful"])
        self.assertIsNone(participants[self.members[2].pk]["is_successful"])

    def test_invalid_or_duplicate_members_do_not_create_group(self):
        for ids in [[], [self.members[0].pk, self.members[0].pk], [self.members[0].pk, 99999]]:
            response = self.client.post("/api/ascents/", {**self.plan, "participant_ids": ids}, format="json")
            self.assertEqual(response.status_code, 400)
        self.assertEqual(Ascent.objects.count(), 0)
        self.assertEqual(AscentParticipant.objects.count(), 0)

    def test_completion_updates_group_and_every_participant(self):
        group = self.create_group()
        response = self.client.post(f"/api/ascents/{group['id']}/complete/", self.completion(group), format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertTrue(response.data["group_success"])
        self.assertEqual(response.data["actual_duration_hours"], 57)
        self.assertTrue(all(person["is_successful"] for person in response.data["participants"]))

    def test_incomplete_or_foreign_or_duplicate_results_do_not_save_anything(self):
        group = self.create_group()
        other = self.create_group()
        completion = self.completion(group)
        variants = [completion["participants"][:1], self.completion(other)["participants"], [completion["participants"][0]] * 2]
        for results in variants:
            response = self.client.post(f"/api/ascents/{group['id']}/complete/", {**completion, "participants": results}, format="json")
            self.assertEqual(response.status_code, 400)
        ascent = Ascent.objects.get(pk=group["id"])
        self.assertIsNone(ascent.actual_end_at)
        self.assertFalse(ascent.participants.exclude(is_successful=None).exists())

    def test_incident_requires_personal_details_and_group_explanation(self):
        group = self.create_group()
        data = self.completion(group)
        data["participants"][0]["incident_type"] = "травма"
        url = f"/api/ascents/{group['id']}/complete/"
        self.assertEqual(self.client.post(url, data, format="json").status_code, 400)
        data["participants"][0]["incident_details"] = "Растяжение голеностопа"
        data["group_notes"] = ""
        self.assertEqual(self.client.post(url, data, format="json").status_code, 400)
        data["group_notes"] = "Группа вернулась раньше срока. Оказана первая помощь."
        data["group_success"] = False
        data["participants"][0]["is_successful"] = False
        self.assertEqual(self.client.post(url, data, format="json").status_code, 200)

    def test_reader_cannot_plan_or_complete(self):
        group = self.create_group()
        reader = User.objects.create_user("reader4", password="Lab4-Reader-9371")
        self.client.force_authenticate(reader)
        self.assertEqual(self.client.post("/api/ascents/", self.plan, format="json").status_code, 403)
        self.assertEqual(self.client.post(f"/api/ascents/{group['id']}/complete/", self.completion(group), format="json").status_code, 403)


class ProfileTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("profile4", password="Lab4-Profile-9371")
        login = self.client.post("/auth/token/login/", {"username": "profile4", "password": "Lab4-Profile-9371"})
        self.client.credentials(HTTP_AUTHORIZATION="Token " + login.data["auth_token"])

    def test_current_user_exposes_role_and_cannot_elevate_it(self):
        self.assertFalse(self.client.get("/auth/users/me/").data["is_staff"])
        response = self.client.patch("/auth/users/me/", {"email": "new@example.com", "is_staff": True}, format="json")
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "new@example.com")
        self.assertFalse(self.user.is_staff)

    def test_password_change_checks_retype_and_invalidates_old_token(self):
        data = {"current_password": "Lab4-Profile-9371", "new_password": "New-Lab4-Pass-7263", "re_new_password": "other"}
        self.assertEqual(self.client.post("/auth/users/set_password/", data).status_code, 400)
        data["re_new_password"] = data["new_password"]
        self.assertEqual(self.client.post("/auth/users/set_password/", data).status_code, 204)
        self.assertEqual(self.client.get("/auth/users/me/").status_code, 401)
