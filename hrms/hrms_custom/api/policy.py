# Copyright (c) 2026, ASHWIN and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import cint, sanitize_html

from hrms.hrms_custom.utils.policy_targeting import (
	_load_targeting_maps,
	get_applicable_policies_for_employee,
	is_employee_in_policy_audience,
)


def _get_active_employee_for_user(user=None):
	user = user or frappe.session.user
	if not user or user in ("Guest", "Administrator"):
		return None
	return frappe.db.get_value(
		"Employee",
		{"user_id": user, "status": "Active"},
		["name", "employee_name", "company", "branch", "department", "designation"],
		as_dict=True,
	)


@frappe.whitelist()
def get_pending_popup_policies(surface="pwa"):
	"""Return unacknowledged active popup HR Policies for the logged-in employee.

	Designed to be fast (<15ms) and strictly fail-open so it can never block Check-In / Check-Out.
	"""
	try:
		surface = (surface or "pwa").strip().lower()
		emp = _get_active_employee_for_user()
		if not emp:
			return []

		applicable = get_applicable_policies_for_employee(emp, popup_only=True, surface=surface)
		if not applicable:
			return []

		acknowledged = set(
			frappe.get_all(
				"Policy Acknowledgement",
				filters={"employee": emp.name, "docstatus": 1},
				pluck="policy",
			)
		)

		pending = []
		for p in applicable:
			if p.name in acknowledged:
				continue
			slug = p.slug or p.name
			deep_link = f"/policies/{slug}?from={surface}"
			raw_desc = p.popup_description or ""
			clean_desc = sanitize_html(raw_desc, always_sanitize=True) if raw_desc else ""
			pending.append(
				{
					"name": p.name,
					"policy_name": p.policy_name,
					"title": (p.popup_title or p.policy_name or "").strip(),
					"description": clean_desc,
					"button_label": (p.popup_button_label or "Read & Acknowledge Policy").strip(),
					"deep_link": deep_link,
					"priority": cint(p.popup_priority or 10),
					"require_acknowledgement_to_close": bool(cint(p.get("require_acknowledgement_to_close"))),
				}
			)
		return pending
	except Exception:
		frappe.log_error(title="HR Policy Popup Fetch Error", message=frappe.get_traceback())
		return []


@frappe.whitelist()
def preview_policy_audience(policy_name):
	"""Return exact target audience & pending acknowledgement counts for HR preview."""
	roles = set(frappe.get_roles(frappe.session.user))
	if not (roles & {"System Manager", "HR Manager", "HR User", "Administrator"}):
		frappe.throw(_("Only HR / System Manager can preview policy audience."), frappe.PermissionError)

	policy = frappe.get_doc("HR Policy", policy_name)
	active_emps = frappe.get_all(
		"Employee",
		filters={"status": "Active"},
		fields=["name", "employee_name", "company", "branch", "department", "designation"],
		order_by="employee_name asc",
	)
	t_maps = _load_targeting_maps([policy.name])
	targeted = [e for e in active_emps if is_employee_in_policy_audience(policy, e, t_maps)]
	targeted_ids = {e.name for e in targeted}

	acked_ids = set(
		frappe.get_all(
			"Policy Acknowledgement",
			filters={"policy": policy.name, "docstatus": 1},
			pluck="employee",
		)
	)
	acked_in_target = targeted_ids & acked_ids
	pending_emps = [e for e in targeted if e.name not in acked_ids]

	return {
		"policy": policy.name,
		"targeted_count": len(targeted),
		"acknowledged_count": len(acked_in_target),
		"pending_count": len(pending_emps),
		"pending_sample": pending_emps[:15],
	}
