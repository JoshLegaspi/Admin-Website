import reflex as rx
from firebase_admin import firestore
from firebase_config import db
import asyncio
import os
from dotenv import load_dotenv
import hashlib
from datetime import datetime, timedelta
from collections import defaultdict

# Load environment variables
load_dotenv()

# Retrieve credentials securely
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
ADMIN_PASSWORD_HASH = hashlib.sha256(os.getenv("ADMIN_PASSWORD").encode()).hexdigest()


class AdminState(rx.State):
    email: str = ""
    password: str = ""
    error: str = ""
    is_logged_in: bool = False
    users: list[dict] = []
    edits: dict[str, dict[str, int]] = {}
    editing_user: dict[str, bool] = {}
    show_confirm_dialog: bool = False
    action_to_confirm: str = ""
    user_to_confirm: str = ""
    show_logout_confirm_dialog: bool = False
    is_loading: bool = False
    search_query: str = ""
    monthly_users_data: list[dict] = []

    # ✅ Notification states
    show_notification: bool = False
    notification_message: str = ""
    notification_type: str = "info"

    # ✅ Sorting state
    sort_field: str = "username"
    sort_order: str = "asc"  # "asc" or "desc"

    # =========================================================
    # AUTH
    # =========================================================
    def login(self):
        password_hash = hashlib.sha256(self.password.encode()).hexdigest()
        if self.email == ADMIN_EMAIL and password_hash == ADMIN_PASSWORD_HASH:
            self.is_logged_in = True
            self.error = ""
            self.load_users()
            self.load_monthly_users_data()
            return rx.redirect("/admin")
        self.error = "Access denied. Invalid credentials."

    def logout(self):
        self.is_logged_in = False
        self.email = ""
        self.password = ""
        self.users = []
        self.edits = {}
        self.editing_user = {}
        self.show_logout_confirm_dialog = False
        self.search_query = ""
        self.monthly_users_data = []
        return rx.redirect("/")

    def confirm_logout(self):
        self.show_logout_confirm_dialog = True

    def cancel_logout(self):
        self.show_logout_confirm_dialog = False

    # =========================================================
    # USER LOADING
    # =========================================================
    def load_users(self):
        self.users = []
        default_stats_doc = db.collection("stats").document("starting_stats").get()
        default_stats = default_stats_doc.to_dict() if default_stats_doc.exists else {}
        self.editing_user = {}

        for doc in db.collection("users").stream():
            data = doc.to_dict()
            uid = doc.id
            creation_date = self.get_user_creation_date(data, doc)

            stats_doc = (
                db.collection("users")
                .document(uid)
                .collection("stats")
                .document("numerical")
                .get()
            )
            stats = stats_doc.to_dict() if stats_doc.exists else {}

            self.users.append({
                "uid": uid,
                "username": data.get("username", ""),
                "creation_date": creation_date,
                "dice": int(stats.get("dice", default_stats.get("dice", 0))),
                "eggs": int(stats.get("eggs", default_stats.get("eggs", 0))),
                "energy": int(stats.get("energy", default_stats.get("energy", 0))),
                "food": int(stats.get("food", default_stats.get("food", 0))),
                "seeds": int(stats.get("seeds", default_stats.get("seeds", 0))),
            })

    # ✅ FIXED HERE
    def get_user_creation_date(self, user_data: dict, doc) -> datetime:
        """Safely extract user creation date from Firestore or user data."""
        possible_fields = [
            'created_at', 'creation_date', 'date_created', 'timestamp',
            'joined_at', 'signup_date', '_created', 'created'
        ]

        # Try to get date from user data first
        for field in possible_fields:
            if field in user_data:
                val = user_data[field]
                if isinstance(val, datetime):
                    return val
                if hasattr(val, "to_datetime"):
                    return val.to_datetime()
                if hasattr(val, "timestamp"):
                    try:
                        return datetime.fromtimestamp(val.timestamp())
                    except Exception:
                        pass

        # Then fallback to Firestore document metadata
        if hasattr(doc, "create_time"):
            creation_time = doc.create_time
            if hasattr(creation_time, "to_datetime"):
                return creation_time.to_datetime()
            else:
                # New SDK: already a datetime-like object
                return creation_time

        # Fallback if all else fails
        return datetime.now()

    # =========================================================
    # MONTHLY STATS
    # =========================================================
    def load_monthly_users_data(self):
        monthly_counts = defaultdict(int)
        for user in self.users:
            creation_date = user.get("creation_date")
            if creation_date:
                month_key = creation_date.strftime("%b %Y")
                monthly_counts[month_key] += 1

        self.monthly_users_data = [
            {"month": month, "count": count}
            for month, count in monthly_counts.items()
        ]

        def get_date_from_month(month_str):
            return datetime.strptime(month_str, "%b %Y")

        self.monthly_users_data.sort(key=lambda x: get_date_from_month(x["month"]))

        if not self.monthly_users_data:
            self.generate_fallback_monthly_data()

    def generate_fallback_monthly_data(self):
        self.monthly_users_data = []
        for i in range(6):
            month_date = datetime.now() - timedelta(days=30 * (5 - i))
            month_key = month_date.strftime("%b %Y")
            self.monthly_users_data.append({"month": month_key, "count": 0})

    @rx.var
    def total_users(self) -> int:
        return len(self.users)

    # =========================================================
    # EDITING / SAVING USERS
    # =========================================================
    def update_edit(self, uid: str, field: str, value: str):
        try:
            val = int(value)
            if uid not in self.edits:
                self.edits[uid] = {}
            self.edits[uid][field] = val
            self.error = ""
        except Exception as e:
            self.error = f"Invalid input for {field}: {str(e)}"

    def start_edit(self, uid: str):
        self.editing_user = {uid: True}

    def cancel_edit(self, uid: str):
        self.editing_user = {}
        if uid in self.edits:
            del self.edits[uid]

    def save_user(self, uid: str):
        uid = str(uid).strip('"')
        if uid in self.edits and self.edits[uid]:
            try:
                doc_ref = (
                    db.collection("users")
                    .document(uid)
                    .collection("stats")
                    .document("numerical")
                )
                print(f"Saving to Firestore → UID: {uid}, Payload: {self.edits[uid]}")
                doc_ref.set(self.edits[uid], merge=True)
                for user in self.users:
                    if user["uid"] == uid:
                        user.update(self.edits[uid])

                del self.edits[uid]
                self.editing_user = {}
                self.error = ""
                self.load_users()
                self.load_monthly_users_data()

                self.notification_message = "✅ Changes have been saved successfully!"
                self.notification_type = "success"
                self.show_notification = True

            except Exception as e:
                self.error = f"Failed to save: {str(e)}"
                print(f"❌ Firestore Save Error: {self.error}")

    def delete_user(self, uid: str):
        try:
            db.collection("users").document(uid).delete()
            self.users = [user for user in self.users if user["uid"] != uid]
            self.load_monthly_users_data()

            self.notification_message = "🗑️ User deleted successfully!"
            self.notification_type = "error"
            self.show_notification = True

        except Exception as e:
            self.error = f"Failed to delete user: {str(e)}"

    # =========================================================
    # CONFIRMATION DIALOGS
    # =========================================================
    def confirm_save(self, uid: str):
        self.show_confirm_dialog = True
        self.action_to_confirm = "save"
        self.user_to_confirm = uid

    def confirm_delete(self, uid: str):
        self.show_confirm_dialog = True
        self.action_to_confirm = "delete"
        self.user_to_confirm = uid

    async def execute_action(self):
        self.is_loading = True
        yield
        await asyncio.sleep(2)

        try:
            if self.action_to_confirm == "save":
                self.save_user(self.user_to_confirm)
            elif self.action_to_confirm == "delete":
                self.delete_user(self.user_to_confirm)
        except Exception as e:
            self.error = f"Action failed: {str(e)}"

        self.is_loading = False
        self.show_confirm_dialog = False
        self.action_to_confirm = ""
        self.user_to_confirm = ""

    def cancel_action(self):
        self.show_confirm_dialog = False
        self.action_to_confirm = ""
        self.user_to_confirm = ""

    # =========================================================
    # NOTIFICATION
    # =========================================================
    def close_notification(self):
        self.show_notification = False

    # =========================================================
    # SORTING & SEARCH
    # =========================================================
    def toggle_sort(self, field: str):
        """Toggle sorting order for a field."""
        if self.sort_field == field:
            self.sort_order = "desc" if self.sort_order == "asc" else "asc"
        else:
            self.sort_field = field
            self.sort_order = "asc"

    @rx.var
    def filtered_users(self) -> list[dict]:
        filtered = self.users
        if self.search_query.strip():
            query = self.search_query.lower()
            filtered = [u for u in self.users if query in u["username"].lower()]

        # ✅ Apply sorting
        reverse = self.sort_order == "desc"
        try:
            filtered.sort(
                key=lambda u: u.get(self.sort_field, 0)
                if isinstance(u.get(self.sort_field), (int, float))
                else str(u.get(self.sort_field, "")).lower(),
                reverse=reverse,
            )
        except Exception:
            pass

        return filtered
