// Aionion HR Branding: Sanitize browser tab title & Desk icon labels, and dynamically hide blocked modules
(function () {
	function cleanTitle() {
		if (document.title && /frappe/i.test(document.title)) {
			document.title = document.title
				.replace(/-\s*Frappe\s*(HR)?/gi, "- Aionion HR")
				.replace(/\bFrappe\s*(HR)?\b/gi, "Aionion HR");
		}
	}

	function cleanDeskLabels() {
		const selectors = [
			".desktop-icon-label",
			".icon-title",
			".folder-title",
			".app-title",
			".case-label",
			".header-subtitle",
		];
		document.querySelectorAll(selectors.join(",")).forEach((el) => {
			if (el.textContent && el.textContent.trim() === "Frappe HR") {
				el.textContent = "Aionion HR";
			}
		});
	}

	function hideBlockedDeskIcons() {
		if (!window.frappe || !frappe.user_roles || frappe.user_roles.includes("System Manager")) {
			return;
		}
		const blocked = (frappe.boot && frappe.boot.user && frappe.boot.user.block_modules) || [];
		if (!blocked.length) return;

		const blockedSet = new Set(blocked.map((m) => m.toLowerCase()));
		// Map Desk Icon labels to their Module Def names when they differ
		const labelToModule = {
			"accounting": "accounts",
			"quality": "quality management",
			"frappe learning": "learning management software",
			"learning": "learning management software",
			"frappe crm": "crm",
			"erpnext settings": "setup",
			"framework": "core",
			"organization": "setup",
			"aionion insurance": "aionion custom",
		};

		document.querySelectorAll("a.desktop-icon, .desktop-icon").forEach((el) => {
			const labelEl = el.querySelector(".icon-title, .desktop-icon-label, .case-label");
			const rawLabel = (
				el.getAttribute("data-id") ||
				el.getAttribute("data-icon-name") ||
				el.getAttribute("data-name") ||
				(labelEl ? labelEl.textContent : "") ||
				""
			).trim();
			if (!rawLabel) return;

			const key = rawLabel.toLowerCase();
			const mappedModule = labelToModule[key] || key;
			if (blockedSet.has(key) || blockedSet.has(mappedModule)) {
				el.style.setProperty("display", "none", "important");
			}
		});
	}

	// Fix ERPNext link formatters blindly appending doc.employee_name / doc.item_name / doc.project_name
	// to secondary Link fields targeting the same DocType (e.g. reviewer/leadership/approver links).
	function fixErpnextLinkFormatters() {
		if (!window.frappe || !frappe.form || !frappe.form.link_formatters) return;
		const targets = {
			Employee: "employee",
			Item: "item_code",
			Project: "project",
		};
		Object.keys(targets).forEach((doctype) => {
			const primaryField = targets[doctype];
			const orig = frappe.form.link_formatters[doctype];
			if (!orig || orig._aionion_wrapped) return;
			const wrapped = function (value, doc, df) {
				if (!value || !doc || !df) return value;
				if (df.fieldname === primaryField) {
					return orig.call(this, value, doc, df);
				}
				if (doc[primaryField] && value === doc[primaryField]) {
					return orig.call(this, value, doc, df);
				}
				return value;
			};
			wrapped._aionion_wrapped = true;
			frappe.form.link_formatters[doctype] = wrapped;
		});
	}

	function applyBranding() {
		cleanTitle();
		cleanDeskLabels();
		hideBlockedDeskIcons();
		fixErpnextLinkFormatters();
	}

	applyBranding();
	setTimeout(applyBranding, 500);
	setTimeout(applyBranding, 1500);
	if (window.jQuery) {
		jQuery(document).on("app_ready", fixErpnextLinkFormatters);
		jQuery(document).on("page-change", applyBranding);
	}

	const titleElem = document.querySelector("title");
	if (titleElem) {
		new MutationObserver(cleanTitle).observe(titleElem, {
			subtree: true,
			characterData: true,
			childList: true,
		});
	}

	if (document.body) {
		new MutationObserver(() => {
			cleanDeskLabels();
			hideBlockedDeskIcons();
		}).observe(document.body, {
			subtree: true,
			childList: true,
		});
	}

	// Non-blocking HR Policy Acknowledgement Popup on Desk (shows once per page load until acknowledged)
	let _deskPolicyPopupChecked = false;
	function checkPendingPolicyPopups() {
		if (_deskPolicyPopupChecked) return;
		if (!window.frappe || !frappe.session || !frappe.session.user || frappe.session.user === "Guest" || frappe.session.user === "Administrator") {
			return;
		}
		if (window.location.pathname && window.location.pathname.startsWith("/policies")) {
			return;
		}
		_deskPolicyPopupChecked = true;
		try {
			frappe.call({
				method: "hrms.hrms_custom.api.policy.get_pending_popup_policies",
				args: { surface: "desk" },
				silent: true,
				callback(r) {
					const policies = (r && r.message) || [];
					if (!policies.length) return;
					const cards = policies
						.map((p) => {
							const title = frappe.utils.escape_html(p.title || p.policy_name || "HR Policy");
							const btnLabel = frappe.utils.escape_html(p.button_label || "Read & Acknowledge Policy");
							const desc = p.description || "<p>Please review and acknowledge this HR policy.</p>";
							const link = frappe.utils.escape_html(p.deep_link || "/policies");
							return `
								<div style="border:1px solid #e5e7eb; border-radius:10px; padding:14px 16px; margin-bottom:12px; background:#f9fafb;">
									<div style="font-weight:700; font-size:14.5px; color:#111827; margin-bottom:6px;">${title}</div>
									<div style="font-size:13px; color:#374151; line-height:1.5; margin-bottom:12px;">${desc}</div>
									<a href="${link}" class="btn btn-primary btn-sm" style="display:inline-flex; align-items:center; gap:6px; font-weight:600;">
										${btnLabel} &rarr;
									</a>
								</div>
							`;
						})
						.join("");

					const isMandatory = policies.some((p) => !!p.require_acknowledgement_to_close);
					let allowClose = !isMandatory;
					const noticeHtml = isMandatory
						? `<div id="ea-policy-mandatory-msg" style="font-size:12.5px; color:#b91c1c; background:#fef2f2; border:1px solid #fecaca; border-radius:8px; padding:8px 12px; margin-bottom:10px; font-weight:500;">Mandatory: Please read and acknowledge the policy below to continue.</div>`
						: "";

					const d = new frappe.ui.Dialog({
						title: __("HR Policy Acknowledgement Pending ({0})", [policies.length]),
						static: isMandatory,
						fields: [
							{
								fieldtype: "HTML",
								fieldname: "policy_popup_html",
								options: `${noticeHtml}<div style="max-height:60vh; overflow-y:auto; padding-top:4px;">${cards}</div>`,
							},
						],
						primary_action_label: isMandatory ? __("I've Acknowledged — Continue") : __("Close"),
						primary_action() {
							if (!isMandatory) {
								d.hide();
								return;
							}
							frappe.call({
								method: "hrms.hrms_custom.api.policy.get_pending_popup_policies",
								args: { surface: "desk" },
								callback(res) {
									const remaining = (res && res.message) || [];
									const stillMandatory = remaining.some((p) => !!p.require_acknowledgement_to_close);
									if (!stillMandatory) {
										allowClose = true;
										d.hide();
										frappe.show_alert({ message: __("Thank you! Policy acknowledged."), indicator: "green" });
									} else {
										d.$wrapper.find("#ea-policy-mandatory-msg").text(
											__("Acknowledgement not recorded yet. Please open the policy link and submit your acknowledgement first.")
										);
									}
								},
							});
						},
					});

					if (isMandatory) {
						d.$wrapper.find(".modal-header .btn-modal-close").hide();
						d.$wrapper.on("hide.bs.modal", (e) => {
							if (!allowClose) {
								e.preventDefault();
								e.stopImmediatePropagation();
							}
						});
					}
					d.show();
				},
			});
		} catch (e) {
			// Strictly fail-open
		}
	}

	setTimeout(checkPendingPolicyPopups, 1200);
})();
