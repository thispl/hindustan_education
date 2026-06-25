# Copyright (c) 2025, TeamPRO and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
from functools import total_ordering
from itertools import count
import frappe
from frappe import permissions
from frappe.utils import cstr, cint, getdate, get_last_day, get_first_day, add_days
from frappe.utils import cstr, add_days, date_diff, getdate, format_date
from math import floor
from frappe import msgprint, _
from calendar import month, monthrange
from datetime import date, timedelta, datetime,time


def execute(filters=None):
    columns = get_columns(filters)
    data = get_data(filters)
    return columns, data

def get_columns(filters):
    columns = []
    columns += [
        _("Student") + ":Data/:170",
        # _('Student') +':Link/Student:100',
        _("Student Name") +":Data/:150",
        _("Institute") +":Data/:230",
        _("Academic Term") +":Data/:150",
        _("Admission Number") + ":Data/:130",
        _("Amount") + ":Currency/:100",
        _("Paid Amount") + ":Currency/:100",
        _("Due Amount") + ":Currency/:100",
    ]
    return columns
def get_data(filters):
    conditions = build_conditions(filters)
    fees = get_fee_data(conditions)
    data = []
    frappe.errprint(fees)
    for f in fees:
        admission = get_admission_number(f.student)
        amount = get_fee_amount(f, filters, 'amount')
        paid_amount = get_fee_amount(f, filters, 'custom_amount_paid')
        due_amount = get_fee_amount(f, filters, 'custom_outstanding_amount')
        
        row = [f.student, f.student_name, f.custom_institute, f.academic_term, admission, amount, paid_amount, due_amount]
        data.append(row)
    
    return data

def build_conditions(filters):
    conditions =''
    if filters.institute:
        conditions += f" AND custom_institute = '{filters.institute}'"
    if filters.program:
        conditions += f" AND program = '{filters.program}'"
    if filters.student:
        conditions += f" AND student = '{filters.student}'"
    if filters.academic_year:
        conditions += f" AND academic_year = '{filters.academic_year}'"
    if filters.academic_term:
        conditions += f" AND academic_term = '{filters.academic_term}'"
    if filters.fees_category:
        fee_name_list = get_fee_names(filters.fees_category)
        if fee_name_list:
            quoted_fee_names = ["'{}'".format(fee) for fee in fee_name_list if fee]
            if quoted_fee_names:
                conditions += f" AND name IN ({', '.join(quoted_fee_names)})"
    if not filters.fees_category:
        frappe.throw("Mandatory fields required in Report Fee\nfees_category")
    return conditions


def get_fee_names(fees_category):
    fee_name_list = []
    fees_category_records = frappe.db.get_all("Fee Component", {'fees_category': fees_category}, ['parent'])
    for fee in fees_category_records:
        fee_doc_name = frappe.db.get_value("Fees", {'name': fee['parent'], 'docstatus': 1}, ['name'])
        if fee_doc_name:
            fee_name_list.append(fee_doc_name)
    return fee_name_list

def get_fee_data(conditions):
    frappe.errprint(conditions)
    query = f"""
        SELECT * 
        FROM `tabFees` 
        WHERE docstatus = 1
        {conditions}
        ORDER BY student ASC
    """
    return frappe.db.sql(query, as_dict=True)

def get_admission_number(student):
    adm_no = frappe.db.get_value("Student", {'name': student}, ['custom_admission_number'])
    return frappe.db.get_value("Admission", {'name': adm_no}, ['admission_number']) if adm_no else ''

def get_fee_amount(fee_record, filters, field):
    return frappe.get_value("Fee Component", {'parent': fee_record.name, 'fees_category': filters.fees_category}, field) or 0.0

