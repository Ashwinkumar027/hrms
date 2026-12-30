app_name = "hrms"
app_title = "Aionion HR"
app_publisher = "Frappe Technologies Pvt. Ltd."
app_description = "Modern HR and Payroll Software"
app_email = "contact@frappe.io"
app_license = "GNU General Public License (v3)"
required_apps = ["frappe/erpnext"]
source_link = "http://github.com/frappe/hrms"
app_logo_url = "/assets/hrms/images/frappe-hr-logo.svg"
app_home = "/desk/people"

add_to_apps_screen = [
	{
		"name": "hrms",
		"logo": "/assets/hrms/images/frappe-hr-logo.svg",
		"title": "Aionion HR",
		"route": "/desk/people",
		"has_permission": "hrms.hr.utils.check_app_permission",
	}
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/hrms/css/hrms.css"
app_include_js = [
	"hrms.bundle.js",
]
app_include_css = "hrms.bundle.css"

# website

# include js, css files in header of web template
# web_include_css = "/assets/hrms/css/hrms.css"
# web_include_js = "/assets/hrms/js/hrms.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "hrms/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
	"Employee": "public/js/erpnext/employee.js",
	"Company": "public/js/erpnext/company.js",
	"Department": "public/js/erpnext/department.js",
	"Timesheet": "public/js/erpnext/timesheet.js",
	"Payment Entry": "public/js/erpnext/payment_entry.js",
	"Journal Entry": "public/js/erpnext/journal_entry.js",
	"Delivery Trip": "public/js/erpnext/delivery_trip.js",
	"Bank Transaction": "public/js/erpnext/bank_transaction.js",
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

calendars = ["Leave Application"]

# Generators
# ----------

# automatically create page for each record of this doctype
website_generators = ["Job Opening"]

website_route_rules = [
	{"from_route": "/hrms/<path:app_path>", "to_route": "hrms"},
	{"from_route": "/hr/<path:app_path>", "to_route": "roster"},
]
# Jinja
# ----------

# add methods and filters to jinja environment
jinja = {
	"methods": [
		"hrms.utils.get_country",
	],
}

# Installation
# ------------

# before_install = "hrms.install.before_install"
after_install = "hrms.install.after_install"
after_migrate = "hrms.setup.update_select_perm_after_install"

setup_wizard_requires = "assets/hrms/js/setup_wizard.js"
setup_wizard_stages = "hrms.setup_wizard.get_setup_stages"
setup_wizard_complete = "hrms.subscription_utils.update_erpnext_access"

extend_bootinfo = "hrms.utils.extend_bootinfo"

# Uninstallation
# ------------

before_uninstall = "hrms.uninstall.before_uninstall"
# after_uninstall = "hrms.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "hrms.utils.before_app_install"
after_app_install = "hrms.setup.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

before_app_uninstall = "hrms.setup.before_app_uninstall"
# after_app_uninstall = "hrms.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "hrms.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

has_upload_permission = {"Employee": "erpnext.setup.doctype.employee.employee.has_upload_permission"}

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
	"Employee": "hrms.overrides.employee_master.EmployeeMaster",
	"Timesheet": "hrms.overrides.employee_timesheet.EmployeeTimesheet",
	"Payment Entry": "hrms.overrides.employee_payment_entry.EmployeePaymentEntry",
	"Project": "hrms.overrides.employee_project.EmployeeProject",
}

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"User": {
		"validate": [
			"erpnext.setup.doctype.employee.employee.validate_employee_role",
			"hrms.overrides.employee_master.update_approver_user_roles",
		],
	},
	"Company": {
		"validate": "hrms.overrides.company.validate_default_accounts",
		"on_update": [
			"hrms.overrides.company.make_company_fixtures",
			"hrms.overrides.company.set_default_hr_accounts",
		],
		"on_trash": "hrms.overrides.company.handle_linked_docs",
	},
	"Holiday List": {
		"on_update": "hrms.utils.holiday_list.invalidate_cache",
		"on_trash": "hrms.utils.holiday_list.invalidate_cache",
	},
	"Timesheet": {"validate": "hrms.hr.utils.validate_active_employee"},
	"Payment Entry": {
		"on_submit": "hrms.hr.doctype.expense_claim.expense_claim.update_payment_for_expense_claim",
		"on_cancel": "hrms.hr.doctype.expense_claim.expense_claim.update_payment_for_expense_claim",
		"on_update_after_submit": "hrms.hr.doctype.expense_claim.expense_claim.update_payment_for_expense_claim",
	},
	"Unreconcile Payment": {
		"on_submit": "hrms.hr.doctype.expense_claim.expense_claim.update_payment_for_expense_claim",
	},
	"Journal Entry": {
		"validate": "hrms.hr.doctype.expense_claim.expense_claim.validate_expense_claim_in_jv",
		"on_submit": [
			"hrms.hr.doctype.expense_claim.expense_claim.update_payment_for_expense_claim",
			"hrms.hr.doctype.full_and_final_statement.full_and_final_statement.update_full_and_final_statement_status",
			"hrms.payroll.doctype.salary_withholding.salary_withholding.update_salary_withholding_payment_status",
		],
		"on_update_after_submit": "hrms.hr.doctype.expense_claim.expense_claim.update_payment_for_expense_claim",
		"on_cancel": [
			"hrms.hr.doctype.expense_claim.expense_claim.update_payment_for_expense_claim",
			"hrms.payroll.doctype.salary_slip.salary_slip.unlink_ref_doc_from_salary_slip",
			"hrms.hr.doctype.full_and_final_statement.full_and_final_statement.update_full_and_final_statement_status",
			"hrms.payroll.doctype.salary_withholding.salary_withholding.update_salary_withholding_payment_status",
		],
	},
	"Loan": {"validate": "hrms.hr.utils.validate_loan_repay_from_salary"},
	"Employee": {
		"validate": "hrms.overrides.employee_master.validate_onboarding_process",
		"on_update": [
			"hrms.overrides.employee_master.update_approver_role",
			"hrms.overrides.employee_master.publish_update",
		],
		"after_insert": [
			"hrms.overrides.employee_master.update_job_applicant_and_offer",
			"hrms.telemetry.on_milestone_insert",
		],
		"on_trash": "hrms.overrides.employee_master.update_employee_transfer",
		"after_delete": "hrms.overrides.employee_master.publish_update",
	},
	"Project": {"validate": "hrms.controllers.employee_boarding_controller.update_employee_boarding_status"},
	"Task": {"on_update": "hrms.controllers.employee_boarding_controller.update_task"},
	# ---- Usage telemetry: recurring feature usage (see hrms/telemetry.py) ----
	"Leave Application": {"on_submit": "hrms.telemetry.on_leave_application_submit"},
	"Expense Claim": {"on_submit": "hrms.telemetry.on_expense_claim_submit"},
	"Attendance Request": {"on_submit": "hrms.telemetry.on_attendance_request_submit"},
	"Shift Request": {"on_submit": "hrms.telemetry.on_shift_request_submit"},
	"Employee Checkin": {"after_insert": "hrms.telemetry.on_employee_checkin"},
	"Payroll Entry": {"on_submit": "hrms.telemetry.on_payroll_entry_submit"},
	"Job Offer": {"on_submit": "hrms.telemetry.on_job_offer_submit"},
	"Appraisal": {"on_submit": "hrms.telemetry.on_appraisal_submit"},
	"Interview": {"on_submit": "hrms.telemetry.on_interview_submit"},
	# ---- Activation telemetry: post-install setup funnel (first-time milestones) ----
	"Shift Type": {"after_insert": "hrms.telemetry.on_milestone_insert"},
	"Leave Type": {"after_insert": "hrms.telemetry.on_milestone_insert"},
	"Salary Structure": {"after_insert": "hrms.telemetry.on_milestone_insert"},
	"Job Opening": {"after_insert": "hrms.telemetry.on_milestone_insert"},
	"Appraisal Cycle": {"after_insert": "hrms.telemetry.on_milestone_insert"},
	"Employee Onboarding": {"after_insert": "hrms.telemetry.on_milestone_insert"},
	"Salary Slip": {"on_submit": "hrms.telemetry.on_milestone_submit"},
}

# Scheduled Tasks
# ---------------

scheduler_events = {
	"all": [
		"hrms.hr.doctype.interview.interview.send_interview_reminder",
	],
	"hourly": [
		"hrms.hr.doctype.daily_work_summary_group.daily_work_summary_group.trigger_emails",
	],
	"hourly_long": [
		"hrms.hr.doctype.shift_type.shift_type.update_last_sync_of_checkin",
		"hrms.hr.doctype.shift_type.shift_type.process_auto_attendance_for_all_shifts",
		"hrms.hr.doctype.shift_schedule_assignment.shift_schedule_assignment.process_auto_shift_creation",
	],
	"daily": [
		"hrms.controllers.employee_reminders.send_birthday_reminders",
		"hrms.controllers.employee_reminders.send_work_anniversary_reminders",
		"hrms.hr.doctype.daily_work_summary_group.daily_work_summary_group.send_summary",
		"hrms.hr.doctype.interview.interview.send_daily_feedback_reminder",
		"hrms.hr.doctype.shift_assignment.shift_assignment.mark_expired_shift_assignments_as_inactive",
		"hrms.hr.doctype.job_opening.job_opening.close_expired_job_openings",
		"hrms.telemetry.capture_daily_attendance_pulse",
	],
	"daily_long": [
		"hrms.hr.doctype.leave_ledger_entry.leave_ledger_entry.process_expired_allocation",
		"hrms.hr.utils.generate_leave_encashment",
		"hrms.hr.utils.allocate_earned_leaves",
	],
	"weekly": ["hrms.controllers.employee_reminders.send_reminders_in_advance_weekly"],
	"monthly": ["hrms.controllers.employee_reminders.send_reminders_in_advance_monthly"],
}

advance_payment_payable_doctypes = ["Leave Encashment", "Gratuity", "Employee Advance"]

invoice_doctypes = ["Expense Claim"]

period_closing_doctypes = ["Payroll Entry"]

accounting_dimension_doctypes = [
	"Expense Claim",
	"Expense Claim Detail",
	"Expense Taxes and Charges",
	"Payroll Entry",
	"Leave Encashment",
]

bank_reconciliation_doctypes = ["Expense Claim"]

audit_trail_doctypes = ["Expense Claim", "Payroll Entry", "Salary Slip", "Leave Encashment", "Gratuity"]

# Testing
# -------

before_tests = "hrms.tests.test_utils.before_tests"

# Overriding Methods
# -----------------------------

# get matching queries for Bank Reconciliation
get_matching_queries = "hrms.hr.utils.get_matching_queries"

regional_overrides = {
	"India": {
		"hrms.hr.utils.calculate_annual_eligible_hra_exemption": "hrms.regional.india.utils.calculate_annual_eligible_hra_exemption",
		"hrms.hr.utils.calculate_hra_exemption_for_period": "hrms.regional.india.utils.calculate_hra_exemption_for_period",
		"hrms.hr.utils.calculate_tax_with_marginal_relief": "hrms.regional.india.utils.calculate_tax_with_marginal_relief",
	},
}

# ERPNext doctypes for Global Search
global_search_doctypes = {
	"Default": [
		{"doctype": "Salary Slip", "index": 19},
		{"doctype": "Leave Application", "index": 20},
		{"doctype": "Expense Claim", "index": 21},
		{"doctype": "Employee Grade", "index": 37},
		{"doctype": "Job Opening", "index": 39},
		{"doctype": "Job Applicant", "index": 40},
		{"doctype": "Job Offer", "index": 41},
		{"doctype": "Salary Structure Assignment", "index": 42},
		{"doctype": "Appraisal", "index": 43},
	],
}

# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "hrms.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
override_doctype_dashboards = {
	"Employee": "hrms.overrides.dashboard_overrides.get_dashboard_for_employee",
	"Holiday List": "hrms.overrides.dashboard_overrides.get_dashboard_for_holiday_list",
	"Task": "hrms.overrides.dashboard_overrides.get_dashboard_for_project",
	"Project": "hrms.overrides.dashboard_overrides.get_dashboard_for_project",
	"Timesheet": "hrms.overrides.dashboard_overrides.get_dashboard_for_timesheet",
	"Bank Account": "hrms.overrides.dashboard_overrides.get_dashboard_for_bank_account",
}

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

ignore_links_on_delete = ["PWA Notification"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"hrms.auth.validate"
# ]

# Translation
# --------------------------------

# Make link fields search translated document names for these DocTypes
# Recommended only for DocTypes which have limited documents with untranslated names
# For example: Role, Gender, etc.
# translated_search_doctypes = []

company_data_to_be_ignored = [
	"Salary Component Account",
	"Salary Structure",
	"Salary Structure Assignment",
	"Payroll Period",
	"Income Tax Slab",
	"Leave Period",
	"Leave Policy Assignment",
	"Employee Onboarding Template",
	"Employee Separation Template",
]

# List of apps whose translatable strings should be excluded from this app's translations.
ignore_translatable_strings_from = ["frappe", "erpnext"]
employee_holiday_list = ["hrms.utils.holiday_list.get_holiday_list_for_employee"]
export_python_type_annotations = True
require_type_annotated_api_methods = True
repost_allowed_doctypes = ["Expense Claim"]


# =============================================================================
# AIONION CUSTOM HOOKS (Merged from hrms_custom into unified hrms fork)
# =============================================================================

def _aionion_ensure_list(val):
    if val is None:
        return []
    return list(val) if isinstance(val, (list, tuple)) else [val]

def _aionion_merge_list_var(g, key, items):
    existing = _aionion_ensure_list(g.get(key))
    for item in _aionion_ensure_list(items):
        if item not in existing:
            existing.append(item)
    g[key] = existing

def _aionion_merge_dict_of_lists(g, key, mapping):
    target = dict(g.get(key) or {})
    for k, v in (mapping or {}).items():
        if k in target:
            merged = _aionion_ensure_list(target[k])
            for item in _aionion_ensure_list(v):
                if item not in merged:
                    merged.append(item)
            target[k] = merged
        else:
            target[k] = v
    g[key] = target

def _aionion_merge_doc_events(g, events):
    target = dict(g.get('doc_events') or {})
    for dt, ev_map in (events or {}).items():
        dt_events = dict(target.get(dt) or {})
        for ev, handlers in ev_map.items():
            merged = _aionion_ensure_list(dt_events.get(ev))
            for h in _aionion_ensure_list(handlers):
                if h not in merged:
                    merged.append(h)
            dt_events[ev] = merged
        target[dt] = dt_events
    g['doc_events'] = target

def _aionion_merge_scheduler_events(g, sched):
    target = dict(g.get('scheduler_events') or {})
    for freq, val in (sched or {}).items():
        if freq == 'cron' and isinstance(val, dict):
            cron_map = dict(target.get('cron') or {})
            for expr, jobs in val.items():
                merged = _aionion_ensure_list(cron_map.get(expr))
                for j in _aionion_ensure_list(jobs):
                    if j not in merged:
                        merged.append(j)
                cron_map[expr] = merged
            target['cron'] = cron_map
        else:
            merged = _aionion_ensure_list(target.get(freq))
            for j in _aionion_ensure_list(val):
                if j not in merged:
                    merged.append(j)
            target[freq] = merged
    g['scheduler_events'] = target

_aionion_merge_list_var(globals(), 'app_include_js', ['/assets/hrms/aionion/js/aionion_branding.js'])
_aionion_merge_list_var(globals(), 'website_route_rules', [{'from_route': '/policies/<slug>', 'to_route': 'policies'}])
_aionion_merge_list_var(globals(), 'after_migrate', ['hrms.hrms_custom.utils.fix_employee_permission.fix_employee_role_permission', 'hrms.hrms_custom.utils.workspace_sidebar.sync_attendance_dashboard_and_sidebar'])
_aionion_merge_list_var(globals(), 'before_request', ['hrms.hrms_custom.monkey_patches.apply'])
_aionion_merge_list_var(globals(), 'before_job', ['hrms.hrms_custom.monkey_patches.apply'])
_aionion_merge_list_var(globals(), 'extend_bootinfo', 'hrms.hrms_custom.utils.workspace_sidebar.extend_bootinfo')
_aionion_merge_list_var(globals(), 'fixtures', [{'dt': 'DocType', 'filters': [['name', '=', 'Offer Letter Print Settings']]}, {'dt': 'DocType', 'filters': [['name', '=', 'Onboarding Task Contact']]}, 'Onboarding Task Contact', {'dt': 'Custom Field', 'filters': [['module', '=', 'HRMS custom'], ['dt', '!=', 'HD Ticket']]}, {'dt': 'Property Setter', 'filters': [['module', '=', 'HRMS custom']]}, {'dt': 'Client Script', 'filters': [['module', '=', 'HRMS custom']]}, {'dt': 'Server Script', 'filters': [['module', '=', 'HRMS custom']]}, {'dt': 'Custom DocPerm', 'filters': [['parent', 'in', ['Attendance Request', 'Shift Request', 'Expense Claim', 'Employee Advance', 'Employee', 'TA Reimbursement Claim', 'Client Visit Proposal']]]}, {'dt': 'Workflow', 'filters': [['name', 'in', ['Attendance Request Approval', 'TA Reimbursement Workflow', 'Employee Onboarding Workflow', 'Manpower Requisition Flow', 'Client Visit Proposal Approval']]]}, {'dt': 'Workflow State', 'filters': [['name', 'in', ['Draft', 'Pending Approval', 'Approved', 'Rejected', 'Pending RM Approval', 'RM Rejected', 'Pending Admin Verification', 'Admin Rejected', 'Pending Accounts Processing', 'On Hold', 'Processed', 'Accounts Rejected', 'Pending Manager Input', 'Pending HR Review', 'Onboarding In Progress', 'Pending Hr Approval', 'Pending Final Approval']]]}, {'dt': 'Workflow Action Master', 'filters': [['name', 'in', ['Submit for Approval', 'Approve', 'Reject', 'Verify', 'Process', 'Hold', 'Assign to Manager', 'Submit Activities', 'HR Approve & Start', 'Submit for HR Approval', 'HR Approve', 'HR Reject', 'Final Approve', 'Final Reject']]]}, {'dt': 'Role', 'filters': [['name', 'in', ['TA Reporting Manager', 'TA Admin Verifier', 'TA Accounts Approver', 'PMS Final Approver']]]}, {'dt': 'Attendance Reason Type', 'filters': [['name', 'in', ['Permission', 'On Duty', 'Missed Attendance', 'Work From Home Allowance', 'Week Off Credit']]]}, {'dt': 'Attendance Reason', 'filters': [['is_active', '=', 1]]}, {'dt': 'Attendance Reason Allocation', 'filters': [['applies_to', '=', 'Company'], ['company', '=', 'AIONION CAPITAL (Demo)'], ['docstatus', '=', 1]]}, {'dt': 'Employee Allowed Shift Location', 'filters': [['enabled', '=', 1]]}, {'dt': 'Print Format', 'filters': [['module', '=', 'HRMS custom']]}, {'dt': 'Report', 'filters': [['module', '=', 'HRMS custom']]}, {'dt': 'Notification', 'filters': [['name', 'in', ['Joining Reminder 1 Day', 'Joining Reminder 10 Days', 'Joining Reminder 45 Days', 'Notify Director After BH Approval', 'TA Claim Submitted - Notify RM', 'TA Claim RM Approved - Notify Admin', 'TA Claim RM Rejected - Notify Employee', 'TA Claim Admin Verified - Notify Accounts', 'TA Claim Admin Rejected - Notify Employee', 'TA Claim Processed - Notify Employee', 'TA Claim On Hold - Notify Employee', 'TA Claim Accounts Rejected - Notify Employee']]]}, {'dt': 'Web Form', 'filters': [['name', 'in', ['career-application', 'job-application', 'candidate-pre-offer-form', 'employee-registration-form', 'employee-fraternization-policy', 'employee-agreement-form', 'esi-enrollment', 'employee-esi-pf']]]}])
_aionion_merge_dict_of_lists(globals(), 'doctype_js', {'Employee': 'public/aionion/js/employee.js', 'Leave Application': 'public/aionion/js/leave_application.js', 'Attendance Request': 'public/aionion/js/attendance_request.js', 'Compensatory Leave Request': 'public/aionion/js/compensatory_leave_request.js', 'Appraisal Cycle': 'public/aionion/js/appraisal_cycle.js', 'Appraisal': 'public/aionion/js/appraisal.js'})
_aionion_merge_dict_of_lists(globals(), 'doctype_list_js', {'Employee': 'public/aionion/js/employee_list.js'})
override_doctype_class = {**globals().get('override_doctype_class', {}), **{'Job Applicant': 'hrms.hrms_custom.overrides.job_applicant.CustomJobApplicant', 'Employee Checkin': 'hrms.hrms_custom.overrides.employee_checkin.MultiLocationEmployeeCheckin', 'Attendance Request': 'hrms.hrms_custom.overrides.attendance_request.CustomAttendanceRequest', 'Employee Onboarding': 'hrms.hrms_custom.overrides.employee_onboarding.CustomEmployeeOnboarding', 'Shift Type': 'hrms.hrms_custom.overrides.shift_type.CustomShiftType', 'Leave Application': 'hrms.hrms_custom.overrides.leave_application.CustomLeaveApplication', 'Interview': 'hrms.hrms_custom.overrides.interview.CustomInterview', 'Compensatory Leave Request': 'hrms.hrms_custom.overrides.compensatory_leave_request.CustomCompensatoryLeaveRequest', 'Appraisal Cycle': 'hrms.hrms_custom.overrides.appraisal_cycle.CustomAppraisalCycle', 'Appraisal': 'hrms.hrms_custom.overrides.appraisal.CustomAppraisal'}}
override_whitelisted_methods = {**globals().get('override_whitelisted_methods', {}), **{'erpnext.setup.doctype.employee.employee.deactivate_sales_person': 'hrms.hrms_custom.overrides.employee.deactivate_sales_person', 'hrms.api.get_doctype_fields': 'hrms.hrms_custom.api.get_doctype_fields', 'frappe.client.get_doc_permissions': 'hrms.hrms_custom.api.get_doc_permissions', 'frappe.model.workflow.get_transitions': 'hrms.hrms_custom.api.get_transitions', 'hrms.api.get_all_employees': 'hrms.hrms_custom.api.employee.get_all_employees'}}
permission_query_conditions = {**globals().get('permission_query_conditions', {}), **{'Attendance Request': 'hrms.hrms_custom.permissions.attendance_request.get_permission_query_conditions', 'Employee': 'hrms.hrms_custom.permissions.employee.get_permission_query_conditions', 'TA Reimbursement Claim': 'hrms.hrms_custom.permissions.ta_reimbursement_claim.get_permission_query_conditions', 'Attendance': 'hrms.hrms_custom.permissions.attendance.get_permission_query_conditions', 'Employee Agreement': 'hrms.hrms_custom.permissions.employee_agreement.get_permission_query_conditions', 'Compensatory Leave Request': 'hrms.hrms_custom.permissions.compensatory_leave_request.get_permission_query_conditions', 'Appraisal': 'hrms.hrms_custom.permissions.appraisal.get_permission_query_conditions', 'PMS Goal Draft': 'hrms.hrms_custom.permissions.pms_goal_draft.get_permission_query_conditions', 'Job Requisition': 'hrms.hrms_custom.permissions.recruitment.job_requisition_query', 'Job Opening': 'hrms.hrms_custom.permissions.recruitment.job_opening_query', 'Job Offer': 'hrms.hrms_custom.permissions.recruitment.job_offer_query', 'Appointment Letter': 'hrms.hrms_custom.permissions.recruitment.appointment_letter_query', 'Staffing Plan': 'hrms.hrms_custom.permissions.recruitment.staffing_plan_query'}}
has_permission = {**globals().get('has_permission', {}), **{'TA Reimbursement Claim': 'hrms.hrms_custom.permissions.ta_reimbursement_claim.has_permission', 'Employee Agreement': 'hrms.hrms_custom.permissions.employee_agreement.has_permission', 'Compensatory Leave Request': 'hrms.hrms_custom.permissions.compensatory_leave_request.has_permission', 'Attendance': 'hrms.hrms_custom.permissions.attendance.has_permission', 'Attendance Request': 'hrms.hrms_custom.permissions.attendance_request.has_permission', 'Appraisal': 'hrms.hrms_custom.permissions.appraisal.has_permission', 'PMS Goal Draft': 'hrms.hrms_custom.permissions.pms_goal_draft.has_permission', 'Job Requisition': 'hrms.hrms_custom.permissions.recruitment.has_permission', 'Job Opening': 'hrms.hrms_custom.permissions.recruitment.has_permission', 'Job Offer': 'hrms.hrms_custom.permissions.recruitment.has_permission', 'Appointment Letter': 'hrms.hrms_custom.permissions.recruitment.has_permission', 'Staffing Plan': 'hrms.hrms_custom.permissions.recruitment.has_permission'}}
_aionion_merge_doc_events(globals(), {'Employee': {'validate': 'hrms.hrms_custom.utils.probation_utils.validate_probation_status', 'after_insert': 'hrms.hrms_custom.utils.user_permissions.create_user_permission_for_employee', 'on_update': ['hrms.hrms_custom.utils.user_permissions.create_user_permission_for_employee', 'hrms.hrms_custom.employee_tree.log_if_tree_broken']}, 'Salary Slip': {'before_save': 'hrms.hrms_custom.utils.salary_slip_tracker.log_salary_component_changes'}, 'Attendance': {'validate': 'hrms.hrms_custom.utils.attendance_lock.check_attendance_lock', 'on_submit': 'hrms.hrms_custom.overrides.attendance_request.sync_approved_permission_to_attendance', 'before_cancel': ['hrms.hrms_custom.utils.attendance_lock.check_attendance_lock', 'hrms.hrms_custom.overrides.compensatory_leave_request.check_approved_comp_off_before_attendance_cancel']}, 'Employee Checkin': {'after_insert': 'hrms.hrms_custom.overrides.attendance_request.sync_permission_window_from_checkin'}, 'Leave Application': {'validate': 'hrms.hrms_custom.utils.attendance_lock.check_leave_application_lock', 'before_submit': 'hrms.hrms_custom.utils.attendance_lock.check_leave_application_lock', 'before_cancel': 'hrms.hrms_custom.utils.attendance_lock.check_leave_application_cancel_lock'}, 'Attendance Request': {'validate': 'hrms.hrms_custom.utils.attendance_lock.check_attendance_request_lock', 'before_submit': 'hrms.hrms_custom.utils.attendance_lock.check_attendance_request_lock', 'before_cancel': 'hrms.hrms_custom.utils.attendance_lock.check_attendance_request_cancel_lock'}, 'Compensatory Leave Request': {'validate': 'hrms.hrms_custom.utils.attendance_lock.check_compensatory_leave_request_lock', 'before_submit': ['hrms.hrms_custom.overrides.compensatory_leave_request.validate_self_approval', 'hrms.hrms_custom.utils.attendance_lock.check_compensatory_leave_request_lock'], 'before_cancel': 'hrms.hrms_custom.utils.attendance_lock.check_compensatory_leave_request_cancel_lock'}, 'Employee Registration Form': {'on_update': 'hrms.hrms_custom.utils.form_fill_tracking.increment_fill_count'}, 'Employee Fraternization Policy': {'on_update': 'hrms.hrms_custom.utils.form_fill_tracking.increment_fill_count'}, 'Employee Agreement': {'on_update': 'hrms.hrms_custom.utils.form_fill_tracking.increment_fill_count'}, 'ESI Enrollment': {'on_update': 'hrms.hrms_custom.utils.form_fill_tracking.increment_fill_count'}, 'Form 11': {'on_update': 'hrms.hrms_custom.utils.form_fill_tracking.increment_fill_count'}, 'Interview': {'before_insert': 'hrms.hrms_custom.api.interview.generate_token'}})
_aionion_merge_scheduler_events(globals(), {'cron': {'30 3 * * *': ['hrms.hrms_custom.utils.upcoming_holiday_notification.send_upcoming_holiday_notifications'], '30 2 * * *': ['hrms.hrms_custom.utils.missing_attendance_email.send_missing_attendance_emails_for_yesterday', 'hrms.hrms_custom.employee_tree.repair_if_broken'], '40 2 * * *': ['hrms.hrms_custom.utils.grace_lop_email.send_grace_lop_emails_for_yesterday'], '0 3 * * *': ['hrms.hrms_custom.utils.lop_summary_email.send_lop_summary_emails']}, 'daily': ['hrms.hrms_custom.utils.document_alerts.send_document_alerts', 'hrms.hrms_custom.utils.pms_notifications.send_pms_daily_reminders_and_results'], 'hourly': ['hrms.hrms_custom.tasks.auto_close_stale_checkins.execute', 'hrms.hrms_custom.api.leegality.reconcile_pending_esigns'], 'hourly_long': ['hrms.hrms_custom.utils.force_absent_missing_checkout.execute']})
