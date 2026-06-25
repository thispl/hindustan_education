// Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.provide("erpnext.accounts.dimensions");

frappe.ui.form.on('Fee Structure', {

	company: function(frm) {
		erpnext.accounts.dimensions.update_dimension(frm, frm.doctype);
	},
	before_cancel: function(frm) {
        if(!frm.doc.custom_cancellation_remarks){
            frappe.validated = false;
            let d = new frappe.ui.Dialog({
                title: 'Provide Cancellation Remarks',
                fields: [
                    {
                        label: 'Cancellation Remarks',
                        fieldname: 'custom_cancellation_remarks',
                        fieldtype: 'Small Text',
                        reqd: 1, 
                        allow_on_submit:1,
                    }
                ],
                primary_action_label: 'Cancel',
                primary_action(values) {
                    frm.set_value('custom_cancellation_remarks', values.custom_cancellation_remarks);
                    frm.save('Update')
                        .then(() => {
                            frappe.call({
                                method: 'frappe.client.cancel',
                                args: {
                                    doctype: frm.doc.doctype,
                                    name: frm.doc.name,
                                },
                                callback: function(r) {
                                    if (!r.exc) {
                                        frm.reload_doc();
                                    } 
                                },
                            });
                        })
        
                    d.hide();
                },
            });
        
            d.show();
            frm.reload_doc();
        }
    },

	onload: function(frm) {
		frm.set_query('academic_term', function() {
			return {
				'filters': {
					'academic_year': frm.doc.academic_year,
					'program':frm.doc.program
				}
			};
		});

		frm.set_query('receivable_account', function(doc) {
			return {
				filters: {
					'account_type': 'Receivable',
					'is_group': 0,
					'company': doc.company
				}
			};
		});
		frm.set_query('income_account', function(doc) {
			return {
				filters: {
					'account_type': 'Income Account',
					'is_group': 0,
					'company': doc.company
				}
			};
		});

		erpnext.accounts.dimensions.setup_dimension_filters(frm, frm.doctype);
	},

	refresh: function(frm) {
		if (frm.doc.docstatus === 1) {
			frm.add_custom_button(__('Create Fee Schedule'), function() {
				frm.events.make_fee_schedule(frm);
			});
		}
	},

	make_fee_schedule: function(frm) {
		frappe.model.open_mapped_doc({
			method: 'education.education.doctype.fee_structure.fee_structure.make_fee_schedule',
			frm: frm
		});
	}
});

frappe.ui.form.on('Fee Component', {
	amount: function(frm) {
		var total_amount = 0;
		for (var i=0;i<frm.doc.components.length;i++) {
			total_amount += frm.doc.components[i].amount;
		}
		frm.set_value('total_amount', total_amount);
	}
});
