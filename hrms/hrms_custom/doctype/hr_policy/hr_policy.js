// Copyright (c) 2026, ASHWIN and contributors
// For license information, please see license.txt

frappe.ui.form.on("HR Policy", {
	refresh(frm) {
		if (!frm.is_new() && frm.doc.slug) {
			frm.add_custom_button(__("Copy Deep Link"), () => {
				const url = `${window.location.origin}/policies/${frm.doc.slug}`;
				frappe.utils.copy_to_clipboard(url);
				frappe.show_alert({
					message: __("Copied policy link: {0}", [url]),
					indicator: "green",
				});
			});

			frm.add_custom_button(__("Preview Policy Page"), () => {
				window.open(`/policies/${frm.doc.slug}`, "_blank");
			});

			frm.add_custom_button(__("Preview Target Audience"), () => {
				frappe.call({
					method: "hrms.hrms_custom.api.policy.preview_policy_audience",
					args: { policy_name: frm.doc.name },
					freeze: true,
					freeze_message: __("Calculating target audience..."),
					callback(r) {
						if (!r.message) return;
						const d = r.message;
						const sample = (d.pending_sample || [])
							.map((e) => `<li>${frappe.utils.escape_html(e.employee_name)} (${frappe.utils.escape_html(e.name)} - ${frappe.utils.escape_html(e.company || "")})</li>`)
							.join("");
						frappe.msgprint({
							title: __("Target Audience Summary: {0}", [frm.doc.policy_name]),
							indicator: "blue",
							message: `
								<div style="line-height: 1.7;">
									<p><b>Targeted Active Employees:</b> ${d.targeted_count}</p>
									<p><b>Already Acknowledged:</b> <span style="color:#16a34a;font-weight:600;">${d.acknowledged_count}</span></p>
									<p><b>Pending (Will See Popup):</b> <span style="color:#d97706;font-weight:600;">${d.pending_count}</span></p>
									${sample ? `<hr><p><b>Sample Pending Employees (first ${d.pending_sample.length}):</b></p><ul>${sample}</ul>` : ""}
								</div>
							`,
						});
					},
				});
			});

			frm.add_custom_button(__("Acknowledgement Status Report"), () => {
				frappe.set_route("query-report", "Policy Acknowledgement Status", {
					policy: frm.doc.name,
				});
			});
		}
	},
});
