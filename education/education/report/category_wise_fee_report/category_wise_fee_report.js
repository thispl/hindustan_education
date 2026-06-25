// Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.query_reports["Category wise Fee Report"] = {
	"filters": [
		{
			"fieldname": "fees_category",
			"label": __("Fee Category"),
			"fieldtype": "Link",
			"width": "100",
			"options": "Fee Category",
			"reqd": 1
		},
		{
			"fieldname": "institute",
			"label": __("Institute"),
			"fieldtype": "Link",
			"width": "100",
			"options": "Institute",
		},
		{
			"fieldname": "program",
			"label": __("Program"),
			"fieldtype": "Link",
			"width": "100",
			"options": "Program",
		},
		{
			"fieldname": "academic_term",
			"label": __("Academic Term"),
			"fieldtype": "Link",
			"width": "100",
			"options": "Academic Term",
		},
		{
			"fieldname": "academic_year",
			"label": __("Academic Year"),
			"fieldtype": "Link",
			"width": "100",
			"options": "Academic Year",
		},
		{
			"fieldname": "student",
			"label": __("Student"),
			"fieldtype": "Link",
			"width": "100",
			"options": "Student",
		},

	]
};
