# Copyright (c) 2026, ASHWIN and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import cint, getdate, today


CHILD_TABLES = (
	("HR Policy Company", "company", "companies"),
	("HR Policy Branch", "branch", "branches"),
	("HR Policy Department", "department", "departments"),
	("HR Policy Designation", "designation", "designations"),
	("HR Policy Employee", "employee", "employees"),
	("HR Policy Excluded Employee", "employee", "exclude_employees"),
)


def _load_targeting_maps(policy_names):
	"""Batch-load all targeting child tables for a list of HR Policy names (no N+1 queries)."""
	maps = {key: {p: set() for p in policy_names} for _, _, key in CHILD_TABLES}
	if not policy_names:
		return maps

	for child_dt, fieldname, key in CHILD_TABLES:
		if not frappe.db.exists("DocType", child_dt):
			continue
		rows = frappe.get_all(
			child_dt,
			filters={"parent": ["in", policy_names], "parenttype": "HR Policy"},
			fields=["parent", fieldname],
		)
		for r in rows:
			val = r.get(fieldname)
			if val and r.parent in maps[key]:
				maps[key][r.parent].add(val)

	return maps


def is_employee_in_policy_audience(policy, emp, targeting_maps):
	"""Return True if an active employee dict matches the policy's Target Audience rules."""
	p_name = policy.name
	mode = policy.get("target_audience") or "Filter by Organization"

	if mode == "Specific Employees Only":
		return emp.name in targeting_maps["employees"].get(p_name, set())

	# Check explicit exclusions first
	if emp.name in targeting_maps["exclude_employees"].get(p_name, set()):
		return False

	if mode == "All Active Employees":
		return True

	# Filter by Organization: AND across non-empty dimensions, OR within each dimension
	comp_set = targeting_maps["companies"].get(p_name, set())
	if comp_set and emp.get("company") not in comp_set:
		return False

	branch_set = targeting_maps["branches"].get(p_name, set())
	if branch_set and emp.get("branch") not in branch_set:
		return False

	dept_set = targeting_maps["departments"].get(p_name, set())
	if dept_set and emp.get("department") not in dept_set:
		return False

	desig_set = targeting_maps["designations"].get(p_name, set())
	if desig_set and emp.get("designation") not in desig_set:
		return False

	return True


def is_popup_active_for_surface(policy, surface=None, ref_date=None):
	"""Check popup master toggle, date schedule window, and surface (pwa / desk)."""
	if not cint(policy.get("show_in_popup")):
		return False

	today_dt = getdate(ref_date or today())
	start_dt = policy.get("popup_start_date")
	end_dt = policy.get("popup_end_date")
	if start_dt and today_dt < getdate(start_dt):
		return False
	if end_dt and today_dt > getdate(end_dt):
		return False

	allowed_surface = (policy.get("popup_surfaces") or "Both Mobile PWA & Desk").strip()
	if surface == "pwa" and allowed_surface == "Desk Only":
		return False
	if surface == "desk" and allowed_surface == "Mobile PWA Only":
		return False

	return True


def get_applicable_policies_for_employee(emp, popup_only=False, surface=None, ref_date=None):
	"""Return all active HR Policy dicts applicable to `emp` (optionally filtered for popup & surface)."""
	if not emp:
		return []

	filters = {"is_active": 1}
	if popup_only:
		filters["show_in_popup"] = 1

	fields = [
		"name",
		"policy_name",
		"slug",
		"deep_link",
		"policy_pdf",
		"show_in_popup",
		"require_acknowledgement_to_close",
		"popup_surfaces",
		"popup_title",
		"popup_description",
		"popup_button_label",
		"popup_priority",
		"popup_start_date",
		"popup_end_date",
		"target_audience",
	]

	policies = frappe.get_all("HR Policy", filters=filters, fields=fields, order_by="policy_name asc")
	if not policies:
		return []

	t_maps = _load_targeting_maps([p.name for p in policies])
	result = []
	for p in policies:
		if popup_only and not is_popup_active_for_surface(p, surface=surface, ref_date=ref_date):
			continue
		if is_employee_in_policy_audience(p, emp, t_maps):
			result.append(p)

	if popup_only:
		result.sort(key=lambda x: (cint(x.get("popup_priority") or 10), (x.get("policy_name") or "").lower()))

	return result
