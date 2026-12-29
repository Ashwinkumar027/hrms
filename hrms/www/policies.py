import frappe

from hrms.hrms_custom.utils.policy_targeting import get_applicable_policies_for_employee


def get_context(context):
	context.no_cache = 1
	slug = frappe.form_dict.get("slug")
	from_surface = (frappe.form_dict.get("from") or "").strip().lower()
	context.from_surface = from_surface

	if frappe.session.user == "Guest":
		target = f"/policies/{slug}" if slug else "/policies"
		if from_surface:
			target = f"{target}?from={from_surface}"
		frappe.local.flags.redirect_location = f"/login?redirect-to={target}"
		raise frappe.Redirect

	emp = frappe.db.get_value(
		"Employee",
		{"user_id": frappe.session.user, "status": "Active"},
		["name", "employee_name", "company", "branch", "department", "designation"],
		as_dict=True,
	)
	context.emp = emp
	context.slug = slug

	if not emp:
		context.error_msg = "No active Employee profile is linked to your user account."
		return

	applicable = get_applicable_policies_for_employee(emp, popup_only=False)
	acked_map = {
		r.policy: r.date
		for r in frappe.get_all(
			"Policy Acknowledgement",
			filters={"employee": emp.name, "docstatus": 1},
			fields=["policy", "date"],
		)
	}

	for p in applicable:
		p["acknowledged"] = p.name in acked_map
		p["ack_date"] = acked_map.get(p.name)

	context.policies = applicable

	if slug:
		selected = next((p for p in applicable if p.slug == slug or p.name == slug), None)
		if not selected:
			context.error_msg = "Policy not found or not applicable to your profile."
			return
		context.selected_policy = selected
