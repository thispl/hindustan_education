// Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.query_reports["Fee Report"] = {
	"filters": [
		{
			"label": __("Institution"),
			"fieldname": "institution",
			"fieldtype": "Link",
			"options": "Institute"
		},
		{
			"label": __("Program Wise"),
			"fieldname": "program_wise",
			"fieldtype": "Link",
			"options": "Program"
		},
		{
			"label": __("Student"),
			"fieldname": "student",
			"fieldtype": "Link",
			"options": "Student"
		},
		{
			"label": __("Student Category"),
			"fieldname": "student_category",
			"fieldtype": "Link",
			"options": "Student Category"
		},
		{
			"label": __("Admission"),
			"fieldname": "admission",
			"fieldtype": "Link",
			"options": "Admission",
			"get_query": function() {
				return {
					filters: {
						"docstatus": 1 // Only show submitted Admission documents
					}
				};
			}
		},
		{
			"label": __("Academic Year"),
			"fieldname": "academic_wise",
			"fieldtype": "Link",
			"options": "Academic Year"
		},
		{
			"label": __("Academic Term"),
			"fieldname": "academic_term",
			"fieldtype": "Link",
			"options": "Academic Term"
		},
		{
			"label": __("Sem"),
			"fieldname": "sem",
			"fieldtype": "Select",
			"options": "\n1\n2\n3\n4\n5\n6"
		}
	]
};
